"""Numeric checkers for the Euclidea-inspired geometry siblings (bands 9-11).

``olympiad_data.traces.geometry`` validates the stage 9-11 trace grammar and
runs, per theorem key, a checker that recomputes the numbers. This module
holds the checkers of the sibling stages of GEOMETRY-VARIANTS-1 and registers
them there (one import at the end of ``geometry.py``).

Each checker reads the configuration from the trace's ``given:`` line, solves
it independently of the generator, and then checks

1. every equation line whose left side is a quantity the checker knows
   (``PT``, ``PT^2``, ``AB``, ...): each purely numeric part of the line must
   evaluate to that quantity, so a wrong subtraction or root anywhere in the
   derivation fails, not only a wrong final line;
2. the last equation line: its last part is the answer.

A checker returns ``(errors, warnings)`` like the checkers in ``geometry.py``.
It never raises on malformed text; a ``given:`` line it cannot read is an
error, because every sibling stage writes it in one canonical form.
"""

from __future__ import annotations

import ast
import math
import re
from fractions import Fraction
from typing import Callable, Mapping, Protocol, Sequence

__all__ = ["EUCLIDEA_CHECKERS", "evaluate_numeric"]

_TOL = 1e-9


class _Trace(Protocol):
    lines: tuple[str, ...]
    by_prefix: Mapping[str, tuple[str, ...]]


Result = tuple[tuple[str, ...], tuple[str, ...]]

_NUM = r"−?\d[\d,]*(?:/\d[\d,]*)?"


def _num(text: str) -> Fraction:
    return Fraction(text.replace(",", "").replace("−", "-"))


# ------------------------------------------------------------------ arithmetic

_SAFE_NODES = (ast.Expression, ast.BinOp, ast.UnaryOp, ast.Constant, ast.Add, ast.Sub, ast.Mult, ast.Div,
               ast.Pow, ast.USub, ast.UAdd, ast.Call, ast.Name, ast.Load, ast.Tuple)

Value = float | tuple[float, ...]


def evaluate_numeric(text: str) -> Value | None:
    """Value of a purely numeric trace expression, or None when it has a letter.

    Reads the trace glyphs: `×` and `·` multiply, `÷` divides, `−` subtracts,
    `^` is a power, `√n` and `k√n` are square roots, `2(…)` is a product,
    `(a,b)` is a point, and `,` between digits groups thousands.
    """

    expr = text.strip()
    if not expr or re.search(r"[A-Za-z]", expr):
        return None
    expr = re.sub(r"(?<=\d),(?=\d{3}(?!\d))", "", expr)
    expr = expr.replace("−", "-").replace("×", "*").replace("·", "*").replace("÷", "/")
    expr = expr.replace("^", "**")
    expr = re.sub(r"(\d)√", r"\1*√", expr)
    expr = re.sub(r"√(\d+(?:\.\d+)?)", r"sqrt(\1)", expr)
    expr = re.sub(r"√\(", "sqrt(", expr)
    expr = re.sub(r"(\d)\(", r"\1*(", expr)
    expr = re.sub(r"\)\(", ")*(", expr)
    try:
        tree = ast.parse(expr, mode="eval")
    except SyntaxError:
        return None
    for node in ast.walk(tree):
        if not isinstance(node, _SAFE_NODES):
            return None
        if isinstance(node, ast.Name) and node.id != "sqrt":
            return None
        if isinstance(node, ast.Call) and not (isinstance(node.func, ast.Name) and node.func.id == "sqrt"):
            return None
        if isinstance(node, ast.BinOp) and isinstance(node.op, ast.Pow) and not (
            isinstance(node.right, ast.Constant) and node.right.value in (2, 3)
        ):
            return None
    try:
        value = eval(compile(tree, "<trace>", "eval"), {"__builtins__": {}}, {"sqrt": math.sqrt})  # noqa: S307 (AST whitelisted above)
    except (ArithmeticError, ValueError, TypeError):
        return None
    if isinstance(value, tuple):
        if not all(isinstance(v, (int, float)) for v in value):
            return None
        return tuple(float(v) for v in value)
    if not isinstance(value, (int, float)):
        return None
    return float(value)


def _close(a: Value, b: Value) -> bool:
    if isinstance(a, tuple) or isinstance(b, tuple):
        return (isinstance(a, tuple) and isinstance(b, tuple) and len(a) == len(b)
                and all(_close(x, y) for x, y in zip(a, b)))
    return abs(a - b) <= _TOL * max(1.0, abs(a), abs(b))


def _show(v: Value) -> str:
    return "(" + ", ".join(f"{x:g}" for x in v) + ")" if isinstance(v, tuple) else f"{v:g}"


def _math_lines(trace: _Trace) -> list[str]:
    out = []
    for line in trace.lines:
        if line.startswith("$") and line.endswith("$") and len(line) >= 2:
            out.append(line[1:-1])
    return out


Known = Mapping[str, "Fraction | float | tuple"]


def _literal(value) -> str:
    if isinstance(value, tuple):
        return "(" + ",".join(_literal(v) for v in value) + ")"
    if isinstance(value, Fraction):
        return f"({value.numerator}/{value.denominator})"
    return f"({float(value)!r})"


def substitute(text: str, known: Known) -> str:
    """Replace every known quantity name in a trace expression by its value."""

    for name in sorted(known, key=len, reverse=True):
        text = re.sub(rf"(?<![A-Za-z'Δ]){re.escape(name)}(?![A-Za-z'_])", lambda _m: _literal(known[name]), text)
    return text


def _check_lines(key: str, trace: _Trace, known: Known, answer_name: str, answer) -> list[str]:
    """Rules 1 and 2 of the module docstring.

    Rule 1 in general form: in each equation line, every part that becomes
    purely numeric once the known quantities are substituted must equal every
    other such part. A line with a quantity the checker does not know is
    checked on the parts it can read.
    """

    errors: list[str] = []
    lines = _math_lines(trace)
    if not lines:
        return [f"{key}: no equation line"]
    for text in lines:
        values = [(part.strip(), evaluate_numeric(substitute(part, known))) for part in text.split("=")]
        values = [(part, v) for part, v in values if v is not None]
        for part, v in values[1:]:
            if not _close(v, values[0][1]):
                errors.append(f"{key}: {text!r}: {values[0][0]!r} = {_show(values[0][1])} but {part!r} = {_show(v)}")
    last = lines[-1].split("=")
    final = evaluate_numeric(last[-1])
    target = evaluate_numeric(_literal(answer))
    if last[0].strip() != answer_name:
        errors.append(f"{key}: the last equation line must state {answer_name}, got {lines[-1]!r}")
    elif final is None or target is None or not _close(final, target):
        errors.append(f"{key}: result {last[-1].strip()!r} is not {answer_name}={_show(target) if target is not None else answer}")
    return errors


def _given(trace: _Trace) -> str:
    given = trace.by_prefix.get("given:", ())
    return given[0] if given else ""


def _fields(key: str, text: str, pattern: str) -> tuple[Fraction, ...] | str:
    m = re.fullmatch(pattern, text)
    if m is None:
        return f"{key}: given line {text!r} is not the canonical form"
    return tuple(_num(g) for g in m.groups())


def _positive(key: str, values: Sequence[Fraction]) -> list[str]:
    return [] if all(v > 0 for v in values) else [f"{key}: every length must be positive, got {list(map(str, values))}"]


# ------------------------------------------------------------------ band 10 circles

def _check_tangent_length(trace: _Trace) -> Result:
    key = "tangent_radius_power"
    fields = _fields(key, _given(trace), rf"given: circle\(O,r=({_NUM})\), OP=({_NUM}), tangent\(PT,T\)")
    if isinstance(fields, str):
        return (fields,), ()
    r, d = fields
    errors = _positive(key, fields)
    if d <= r:
        errors.append(f"{key}: P must be outside the circle (OP={d} > r={r})")
        return tuple(errors), ()
    pt = math.sqrt(d * d - r * r)
    errors += _check_lines(key, trace, {"PT": pt, "OP": d, "OT": r}, "PT", pt)
    return tuple(errors), ()


def _check_chord_midpoint(trace: _Trace) -> Result:
    key = "chord_midpoint_perpendicular"
    fields = _fields(key, _given(trace), rf"given: circle\(O,r=({_NUM})\), chord\(AB\), midpoint\(M,AB\), OM=({_NUM})")
    if isinstance(fields, str):
        return (fields,), ()
    r, om = fields
    errors = _positive(key, fields)
    if om >= r:
        errors.append(f"{key}: a chord's midpoint lies inside the circle (OM={om} < r={r})")
        return tuple(errors), ()
    am = math.sqrt(r * r - om * om)
    errors += _check_lines(key, trace, {"AM": am, "AB": 2 * am, "OA": r, "OM": om}, "AB", 2 * am)
    return tuple(errors), ()


def _check_thales(trace: _Trace) -> Result:
    key = "thales_right_angle"
    fields = _fields(key, _given(trace), rf"given: diameter\(AB\)=({_NUM}), C∈circle\(AB\), CA=({_NUM})")
    if isinstance(fields, str):
        return (fields,), ()
    ab, ca = fields
    errors = _positive(key, fields)
    if ca >= ab:
        errors.append(f"{key}: a chord CA is shorter than the diameter (CA={ca} < AB={ab})")
        return tuple(errors), ()
    cb = math.sqrt(ab * ab - ca * ca)
    errors += _check_lines(key, trace, {"CB": cb, "AB": ab, "CA": ca}, "CB", cb)
    return tuple(errors), ()


def _check_incircle(trace: _Trace) -> Result:
    key = "incircle_equal_tangents"
    fields = _fields(
        key,
        _given(trace),
        rf"given: incircle\(△ABC\), touch\(D∈BC,E∈CA,F∈AB\), BC=({_NUM}), CA=({_NUM}), AB=({_NUM})",
    )
    if isinstance(fields, str):
        return (fields,), ()
    a, b, c = fields
    errors = _positive(key, fields)
    if not (a + b > c and b + c > a and c + a > b):
        errors.append(f"{key}: sides {a}, {b}, {c} violate the triangle inequality")
        return tuple(errors), ()
    s = (a + b + c) / 2
    af = s - a
    known = {"AF": af, "x": s - a, "y": s - b, "z": s - c}
    errors += _check_lines(key, trace, known, "AF", af)
    return tuple(errors), ()


# ------------------------------------------------------------------ band 11 coordinates

_PT = rf"\(({_NUM}), ({_NUM})\)"


def _goal(trace: _Trace) -> str:
    goal = trace.by_prefix.get("goal:", ())
    return goal[0].removeprefix("goal:").strip() if goal else ""


def _check_circumcentre(trace: _Trace) -> Result:
    key = "circumcenter_perpendicular_bisectors"
    fields = _fields(key, _given(trace), rf"given: A={_PT}, B={_PT}, C={_PT}")
    if isinstance(fields, str):
        return (fields,), ()
    xa, ya, xb, yb, xc, yc = fields
    a1, b1, c1 = 2 * (xb - xa), 2 * (yb - ya), xb * xb + yb * yb - xa * xa - ya * ya
    a2, b2, c2 = 2 * (xc - xb), 2 * (yc - yb), xc * xc + yc * yc - xb * xb - yb * yb
    det = a1 * b2 - b1 * a2
    if det == 0:
        return (f"{key}: A, B, C are collinear; no circle passes through them",), ()
    ox, oy = (c1 * b2 - b1 * c2) / det, (a1 * c2 - c1 * a2) / det
    r_sq = (xa - ox) ** 2 + (ya - oy) ** 2
    known = {"x": ox, "y": oy, "Δ": det, "O": (ox, oy), "R": math.sqrt(r_sq)}
    goal = _goal(trace)
    if goal == "R":
        return tuple(_check_lines(key, trace, known, "R", math.sqrt(r_sq))), ()
    if goal == "O=(x, y)":
        return tuple(_check_lines(key, trace, known, "O", (ox, oy))), ()
    return (f"{key}: goal {goal!r} is neither the centre nor the radius",), ()


def _check_bisector(trace: _Trace) -> Result:
    key = "perpendicular_bisector_locus"
    given = _given(trace)
    axis = _fields(key, given, rf"given: A={_PT}, B={_PT}, P=\(x, 0\)")
    if not isinstance(axis, str):
        a1, a2, b1, b2 = axis
        if a1 == b1:
            return (f"{key}: AB is vertical, so its bisector is parallel to the x-axis",), ()
        x = (b1 * b1 + b2 * b2 - a1 * a1 - a2 * a2) / (2 * (b1 - a1))
        return tuple(_check_lines(key, trace, {"x": x}, "x", x)), ()
    member = _fields(key, given, rf"given: A={_PT}, B={_PT}, P={_PT}")
    if isinstance(member, str):
        return (member,), ()
    a1, a2, b1, b2, p1, p2 = member
    pa, pb = (p1 - a1) ** 2 + (p2 - a2) ** 2, (p1 - b1) ** 2 + (p2 - b2) ** 2
    errors = _check_lines(key, trace, {"PA": math.sqrt(pa), "PB": math.sqrt(pb)}, "PB^2", pb)
    want = f"check: {_int_text(pa)}{'=' if pa == pb else '≠'}{_int_text(pb)}"
    checks = trace.by_prefix.get("check:", ())
    if not checks or checks[-1] != want:
        errors.append(f"{key}: the verdict line must be {want!r}, got {checks[-1] if checks else None!r}")
    return tuple(errors), ()


def _int_text(value: Fraction) -> str:
    n = int(value)
    return ("−" if n < 0 else "") + f"{abs(n):,}"


def _check_reflection(trace: _Trace) -> Result:
    key = "reflection_perpendicular_bisector"
    fields = _fields(key, _given(trace), rf"given: P={_PT}, A={_PT}, B={_PT}")
    if isinstance(fields, str):
        return (fields,), ()
    p1, p2, a1, a2, b1, b2 = fields
    u1, u2, v1, v2 = b1 - a1, b2 - a2, p1 - a1, p2 - a2
    if (u1, u2) == (0, 0):
        return (f"{key}: A and B coincide; they fix no line",), ()
    if v1 * u2 - v2 * u1 == 0:
        return (f"{key}: P lies on the mirror line",), ()
    t = (v1 * u1 + v2 * u2) / (u1 * u1 + u2 * u2)
    h = (a1 + t * u1, a2 + t * u2)
    q = (2 * h[0] - p1, 2 * h[1] - p2)
    known = {"t": t, "H": h, "P'": q, "B−A": (u1, u2), "P−A": (v1, v2)}
    return tuple(_check_lines(key, trace, known, "P'", q)), ()


def _check_parallelogram(trace: _Trace) -> Result:
    key = "parallelogram_law"
    given = _given(trace)
    general = _fields(key, given, rf"given: parallelogram\(ABCD\), AB=({_NUM}), BC=({_NUM}), AC=({_NUM})")
    if not isinstance(general, str):
        a, b, e = general
        errors = _positive(key, general)
        if not (abs(a - b) < e < a + b):
            return (*errors, f"{key}: AB, BC, AC={a}, {b}, {e} form no triangle"), ()
        bd = math.sqrt(2 * a * a + 2 * b * b - e * e)
        return (*errors, *_check_lines(key, trace, {"BD": bd, "AB": a, "BC": b, "AC": e}, "BD", bd)), ()
    rhombus = _fields(key, given, rf"given: rhombus\(ABCD\), AC=({_NUM}), BD=({_NUM})")
    if isinstance(rhombus, str):
        return (rhombus,), ()
    ac, bd = rhombus
    errors = _positive(key, rhombus)
    ab = math.sqrt((ac * ac + bd * bd) / 4)
    return (*errors, *_check_lines(key, trace, {"AB": ab, "AC": ac, "BD": bd}, "AB", ab)), ()


def _check_shortest_path(trace: _Trace) -> Result:
    key = "reflection_shortest_path"
    fields = _fields(key, _given(trace), rf"given: P={_PT}, Q={_PT}, X∈x-axis")
    if isinstance(fields, str):
        return (fields,), ()
    x1, y1, x2, y2 = fields
    if y1 <= 0 or y2 <= 0:
        return (f"{key}: P and Q must lie above the x-axis",), ()
    least = math.sqrt((x2 - x1) ** 2 + (y1 + y2) ** 2)
    cross = x1 + (x2 - x1) * y1 / (y1 + y2)
    known = {"PQ'": least, "X": (cross, Fraction(0)), "min": least}
    errors = _check_lines(key, trace, known, "min", least)
    reflected = f"Q'=({_int_text(x2)}, {_int_text(-y2)})"
    if not any(reflected in f for f in trace.by_prefix.get("fact:", ())):
        errors.append(f"{key}: the fact line must name the reflection {reflected}")
    return tuple(errors), ()


def _check_sixty(trace: _Trace) -> Result:
    key = "law_of_cosines_sixty"
    fields = _fields(key, _given(trace), rf"given: △ABC, ∠BAC=({_NUM})°, AB=({_NUM}), AC=({_NUM})")
    if isinstance(fields, str):
        return (fields,), ()
    angle, ab, ac = fields
    if angle != 60:
        return (f"{key}: the lane is the 60° case, got {angle}°",), ()
    errors = _positive(key, (ab, ac))
    bc = math.sqrt(ab * ab + ac * ac - ab * ac)
    return (*errors, *_check_lines(key, trace, {"BC": bc, "AB": ab, "AC": ac}, "BC", bc)), ()


def _check_right_angle(trace: _Trace) -> Result:
    key = "right_angle_dot_product"
    fields = _fields(key, _given(trace), rf"given: A={_PT}, B={_PT}, C={_PT}")
    if isinstance(fields, str):
        return (fields,), ()
    a1, a2, b1, b2, c1, c2 = fields
    if (c1, c2) in ((a1, a2), (b1, b2)):
        return (f"{key}: C coincides with A or B; the angle is undefined",), ()
    ca, cb = (a1 - c1, a2 - c2), (b1 - c1, b2 - c2)
    dot = ca[0] * cb[0] + ca[1] * cb[1]
    errors = _check_lines(key, trace, {"CA·CB": dot, "CA": ca, "CB": cb}, "CA·CB", dot)
    want = f"check: {_int_text(dot)}{'=' if dot == 0 else '≠'}0"
    checks = trace.by_prefix.get("check:", ())
    if not checks or checks[-1] != want:
        errors.append(f"{key}: the verdict line must be {want!r}, got {checks[-1] if checks else None!r}")
    return tuple(errors), ()


def _check_chords(trace: _Trace) -> Result:
    key = "intersecting_chords_product"
    fields = _fields(key, _given(trace), rf"given: chords_intersect\(AB,CD,P\), PA=({_NUM}), PB=({_NUM}), PC=({_NUM})")
    if isinstance(fields, str):
        return (fields,), ()
    pa, pb, pc = fields
    errors = _positive(key, fields)
    pd = pa * pb / pc
    return (*errors, *_check_lines(key, trace, {"PD": pd, "PA": pa, "PB": pb, "PC": pc}, "PD", pd)), ()


EUCLIDEA_CHECKERS: dict[str, Callable[[_Trace], Result]] = {
    "tangent_radius_power": _check_tangent_length,
    "chord_midpoint_perpendicular": _check_chord_midpoint,
    "thales_right_angle": _check_thales,
    "incircle_equal_tangents": _check_incircle,
    "circumcenter_perpendicular_bisectors": _check_circumcentre,
    "perpendicular_bisector_locus": _check_bisector,
    "reflection_perpendicular_bisector": _check_reflection,
    "parallelogram_law": _check_parallelogram,
    "reflection_shortest_path": _check_shortest_path,
    "law_of_cosines_sixty": _check_sixty,
    "right_angle_dot_product": _check_right_angle,
    "intersecting_chords_product": _check_chords,
}
