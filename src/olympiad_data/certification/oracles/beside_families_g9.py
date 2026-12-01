"""Band-9 beside-sibling recomputes (9.10-9.16), for ``beside_siblings.FAMILY_MODULES``.

Each function recomputes the verdict (or value) from the drawn data on
``cert_payload`` with its own arithmetic, and names the ``check:`` text the
trace must carry for a bound proof leaf. Nothing here imports the generator.
"""

from __future__ import annotations

from olympiad_data.certification.oracles.beside_siblings import Unknown


def _n(v: int) -> str:
    if v < 0:
        raise Unknown("negative length")
    return f"{v:,}"


def _pos_int(data: dict, key: str) -> int:
    v = data[key]
    if not isinstance(v, int) or v <= 0:
        raise Unknown(f"{key} must be a positive integer, got {v!r}")
    return v


def _verdict(left: int, right: int, yes: str, no: str) -> tuple[str, tuple[str, ...], tuple[str, ...]]:
    ok = left == right
    return (yes if ok else no), (f"check: {_n(left)}{'=' if ok else '≠'}{_n(right)}",), (f"lhs={left}", f"rhs={right}")


def _altitude_claim(data: dict):
    """9.10: a right triangle with hypotenuse segments p, q has altitude h iff h² = p·q."""
    p, q, h = (_pos_int(data, k) for k in ("p", "q", "h"))
    return _verdict(h * h, p * q, "valid altitude", "reject altitude claim")


def _common_height_claim(data: dict):
    """9.11: areas x, y over bases in ratio m/n with a common apex iff x·n = y·m."""
    m, n, x, y = (_pos_int(data, k) for k in ("m", "n", "x", "y"))
    return _verdict(x * n, y * m, "consistent equal heights", "reject common-height claim")


def _correspondence_claim(data: dict):
    """9.12: the similarity A,B,C -> D,E,F with AB/DE = m/n is consistent with BC = b,
    EF = e iff b·n = e·m (the witness is a scaled right isosceles triangle)."""
    m, n, b, e = (_pos_int(data, k) for k in ("m", "n", "b", "e"))
    return _verdict(b * n, e * m, "valid correspondence", "reject correspondence")


def _special_right_claim(data: dict):
    """9.13: in a 30-60-90 triangle the hypotenuse is twice the short leg; the
    sides are (s, s√3, 2s)."""
    s = _pos_int(data, "s")
    if data.get("kind") == "claim":
        c = _pos_int(data, "c")
        verdict, _, details = _verdict(c, 2 * s, "valid hypotenuse claim", "reject hypotenuse claim")
        rel = "=" if c == 2 * s else "≠"
        return verdict, (f"check: {_n(c)}{rel}{_n(2 * s)}",), details
    if data.get("kind") == "sides":
        long_leg = "√3" if s == 1 else f"{_n(s)}√3"
        answer = f"({_n(s)}, {long_leg}, {_n(2 * s)})"
        return answer, (f"={_n(4 * s * s)}={_n(2 * s)}²=AB²",), (f"s={s}",)
    raise Unknown(f"kind {data.get('kind')!r}")


def _deg(v: int) -> str:
    return f"{'−' if v < 0 else ''}{abs(v)}°"


def _angle(data: dict, key: str) -> int:
    v = _pos_int(data, key)
    if v >= 180:
        raise Unknown(f"{key}={v} is not an angle of a triangle")
    return v


def _isosceles_claim(data: dict):
    """9.14: AB = AC with angles a, b, c at A, B, C exists iff b = c (base
    angles) and a + b + c = 180 (angle sum)."""
    a, b, c = (_angle(data, k) for k in ("a", "b", "c"))
    total = a + b + c
    ok = b == c and total == 180
    mark = f"check: {_deg(b - c)}{'=' if b == c else '≠'}0°,{total}°{'=' if total == 180 else '≠'}180°"
    return ("consistent isosceles angles" if ok else "reject isosceles claim"), (mark,), (f"b-c={b - c}", f"sum={total}")


def _triangle_claim(data: dict):
    """9.15: a triangle with angles a, b, c at A, B, C exists iff a + b + c = 180."""
    a, b, c = (_angle(data, k) for k in ("a", "b", "c"))
    total = a + b + c
    ok = total == 180
    return ("valid triangle angles" if ok else "reject triangle claim"), (f"check: {total}°{'=' if ok else '≠'}180°",), (f"sum={total}",)


def _parallel_claim(data: dict):
    """9.16: with A, D on one side of the transversal and F beyond C, the lines
    AB and CD are parallel iff the corresponding angles ∠ABC and ∠DCF are equal."""
    t, u = _angle(data, "t"), _angle(data, "u")
    ok = t == u
    return ("parallel" if ok else "not parallel"), (f"check: {_deg(t - u)}{'=' if ok else '≠'}0°",), (f"t={t}", f"u={u}")


FAMILIES = {
    "altitude_claim": _altitude_claim,
    "common_height_claim": _common_height_claim,
    "correspondence_claim": _correspondence_claim,
    "special_right_claim": _special_right_claim,
    "isosceles_claim": _isosceles_claim,
    "triangle_claim": _triangle_claim,
    "parallel_claim": _parallel_claim,
}
