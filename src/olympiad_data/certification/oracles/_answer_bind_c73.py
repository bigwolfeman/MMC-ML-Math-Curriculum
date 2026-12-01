"""Cluster answer binders for the stage 71-84 breadth band (see _answer_bind).

Each binder recomputes the canonical answer for its substage from the payload's
VERIFIED check fields (op-recomputed => canonical for recompute ops; canonical
witness recomputed from grounded inputs for sufficiency ops) and returns the
answer STRING the generator emits. Return None (raise _Skip) when the payload
does not carry this substage's answer-bearing op, so oracle-level op fixtures
that reuse the substage name for a different op stay unbound (lenient).
"""

from __future__ import annotations

from fractions import Fraction
from typing import Any

from olympiad_data.certification.oracles._answer_bind import (  # noqa: F401
    _Skip,
    _find,
    _fs,
    _g_from4,
    _gfmt,
    _has,
    _int,
    _rat,
    register_binders,
)

# ---------------------------------------------------------------------------
# Stage 73 -- Complex Methods I.
# (verified_goal_breadth_c1._complex73_data / _ops_complex.py)
# ---------------------------------------------------------------------------


def _surd_str(triple: Any, d: int) -> str:
    """Mirror ``verified_goal_breadth_c1._roots_check``'s ``side_str`` render
    of a quadratic-surd triple ``[a, b, c]`` meaning ``(a + b*sqrt(d))/c``."""

    if (
        not isinstance(triple, list)
        or len(triple) != 3
        or not all(isinstance(part, int) and not isinstance(part, bool) for part in triple)
        or triple[2] == 0
    ):
        raise _Skip(f"not a surd triple: {triple!r}")
    a, b, c = triple
    if b == 0:
        return str(Fraction(a, c))
    sign = "+" if b >= 0 else "-"
    return f"({a}{sign}{abs(b)}sqrt{d})/{c}"


def _b_73_arith(checks: list[dict]) -> str:
    # 73.1 (gaussian arithmetic / conj-div), 73.4 (az+b transform), and the
    # 73.8 assembly all render the same "w=<gfmt(result)>" from the op's
    # verified ``result`` field.
    c = _find(checks, "gaussian_rat_arith")
    w = _g_from4(c.get("result"))
    return f"w={_gfmt(w)}"


def _b_73_2(checks: list[dict]) -> str:
    c = _find(checks, "demoivre_pow")
    n = _int(c.get("n"))
    result = _g_from4(c.get("result"))
    return f"z^{n}={_gfmt(result)}"


def _b_73_3(checks: list[dict]) -> str:
    c = _find(checks, "roots_of_unity")
    d = _int(c.get("d"))
    side_str = _surd_str(c.get("side2"), d)
    return f"side2={side_str}"


def _b_73_5(checks: list[dict]) -> str:
    c = _find(checks, "complex_circle_line")
    verdicts: list[str] = []
    if "on_circle" in c:
        on_circle = c.get("on_circle")
        if not isinstance(on_circle, bool):
            raise _Skip("on_circle not bool")
        verdicts.append(f"on_circle={on_circle}")
    if "on_line" in c:
        on_line = c.get("on_line")
        if not isinstance(on_line, bool):
            raise _Skip("on_line not bool")
        verdicts.append(f"on_line={on_line}")
    if not verdicts:
        raise _Skip("no circle/line verdict fields present")
    return ",".join(verdicts)


def _b_73_6(checks: list[dict]) -> str:
    c = _find(checks, "conj_pair_gate")
    conj_forced = c.get("conj_forced")
    if not isinstance(conj_forced, bool):
        raise _Skip("conj_forced not bool")
    return "conj_forced" if conj_forced else "conj_not_forced"


def _b_73_7(checks: list[dict]) -> str:
    c = _find(checks, "mobius_eval")
    expect_undefined = c.get("expect_undefined", False)
    if not isinstance(expect_undefined, bool):
        raise _Skip("expect_undefined not bool")
    if expect_undefined:
        return "pole"
    result = _g_from4(c.get("result"))
    return f"w={_gfmt(result)}"


BINDERS: dict = {
    "73.1": _b_73_arith,
    "73.2": _b_73_2,
    "73.3": _b_73_3,
    "73.4": _b_73_arith,
    "73.5": _b_73_5,
    "73.6": _b_73_6,
    "73.7": _b_73_7,
    "73.8": _b_73_arith,
}

register_binders(BINDERS)
