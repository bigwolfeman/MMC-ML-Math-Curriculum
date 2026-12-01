"""Exact algebra, inequality, and functional-equation certification oracles."""

from __future__ import annotations

import itertools
import math
import re
from collections.abc import Callable
from fractions import Fraction
from typing import Protocol

from olympiad_data.certification.levels import CertificationLevel
from olympiad_data.certification.oracles import (
    OracleCertification,
    refuted_check,
    unknown_check,
    verified_check,
)
from olympiad_data.generators.base import Problem
from olympiad_data.traces.strategy import StrategyTraceValidationReport


_BACKEND = "python-algebra-oracle"
_NUM = r"[+-]?\d[\d,]*"


class _Match3(Protocol):
    def group(self, index: int) -> str: ...


class _FiniteTableMatch:
    def __init__(self, iterations: str, start: str, value: str) -> None:
        self._groups = (iterations, start, value)

    def group(self, index: int) -> str:
        return self._groups[index - 1]


def certify(
    problem: Problem,
    trace_report: StrategyTraceValidationReport,
) -> OracleCertification:
    """Certify parseable algebra-family traces without trusting prose claims."""

    if not trace_report.valid:
        return OracleCertification()

    lines = tuple(getattr(step, "content", str(step)).strip() for step in problem.steps)
    for checker in _CHECKERS:
        result = checker(problem, lines, trace_report)
        if result is not None:
            return result

    if _is_algebra_certification_stage(problem):
        return _unknown("algebra_oracle", "no exact parseable algebra oracle matched this trace")
    return OracleCertification()


def _is_algebra_certification_stage(problem: Problem) -> bool:
    root_stage = str(problem.stage).split(".", 1)[0]
    return root_stage in {"12", "13", "14", "22"} or (
        root_stage == "28" and getattr(problem.domain, "name", None) == "ALGEBRA"
    )


def _verified(id: str, message: str, *, level: CertificationLevel, details: tuple[str, ...] = ()) -> OracleCertification:
    return OracleCertification(
        checks=(
            verified_check(
                id=id,
                backend=_BACKEND,
                kind="exact_algebra_oracle",
                message=message,
                details=details,
            ),
        ),
        achieved_level=level,
    )


def _refuted(id: str, message: str, *, details: tuple[str, ...] = ()) -> OracleCertification:
    return OracleCertification(
        checks=(
            refuted_check(
                id=id,
                backend=_BACKEND,
                kind="exact_algebra_oracle",
                message=message,
                details=details,
            ),
        )
    )


def _unknown(id: str, message: str, *, details: tuple[str, ...] = ()) -> OracleCertification:
    return OracleCertification(
        checks=(
            unknown_check(
                id=id,
                backend=_BACKEND,
                kind="exact_algebra_oracle",
                message=message,
                details=details,
            ),
        )
    )


def _answer_result(
    *,
    id: str,
    problem: Problem,
    expected: Fraction | str,
    level: CertificationLevel,
    evidence: str,
) -> OracleCertification:
    if _answer_matches(problem.answer, expected):
        return _verified(
            id,
            f"exact oracle recomputed answer {problem.answer!r}",
            level=level,
            details=(evidence,),
        )
    return _refuted(
        id,
        f"answer {problem.answer!r} does not match exact oracle value {_format_expected(expected)!r}",
        details=(evidence,),
    )


def _answer_matches(answer: str, expected: Fraction | str) -> bool:
    if isinstance(expected, Fraction):
        parsed = _parse_fraction(answer)
        return parsed == expected
    return answer.strip() == expected


def _format_expected(expected: Fraction | str) -> str:
    if isinstance(expected, Fraction):
        return _fmt_fraction(expected)
    return expected


def _fmt_int(value: int) -> str:
    return f"{value:,}"


def _line(lines: tuple[str, ...], prefix: str, contains: str | None = None) -> str | None:
    for line in lines:
        if line.startswith(prefix) and (contains is None or contains in line):
            return line
    return None


def _parse_int(text: str) -> int:
    return int(text.replace(",", "").replace("−", "-"))


def _parse_fraction(text: str) -> Fraction | None:
    value = text.strip().replace("−", "-")
    if not re.fullmatch(r"[+-]?\d[\d,]*(?:/[+-]?\d[\d,]*)?", value):
        return None
    if "/" in value:
        numerator, denominator = value.split("/", 1)
        denominator_int = _parse_int(denominator)
        if denominator_int == 0:
            return None
        return Fraction(_parse_int(numerator), denominator_int)
    return Fraction(_parse_int(value), 1)


def _fmt_fraction(value: Fraction) -> str:
    if value.denominator == 1:
        return f"{value.numerator:,}"
    sign = "-" if value < 0 else ""
    return f"{sign}{abs(value.numerator):,}/{value.denominator:,}"


def _ints(pattern: str, text: str) -> tuple[int, ...] | None:
    match = re.search(pattern, text)
    if match is None:
        return None
    return tuple(_parse_int(group) for group in match.groups())


def _parse_linear(expr: str) -> tuple[int, int] | None:
    compact = expr.replace(" ", "")
    if "x" not in compact:
        constant = _parse_fraction(compact)
        if constant is None or constant.denominator != 1:
            return None
        return 0, constant.numerator
    match = re.fullmatch(r"(?:(?P<coeff>[+-]?(?:\d[\d,]*)?)x)?(?P<const>[+-]\d[\d,]*)?", compact)
    if match is None:
        return None
    coeff_text = match.group("coeff")
    const_text = match.group("const")
    if "x" in compact:
        if coeff_text in {None, "", "+"}:
            coeff = 1
        elif coeff_text == "-":
            coeff = -1
        else:
            coeff = _parse_int(coeff_text)
    else:
        coeff = 0
    const = _parse_int(const_text) if const_text else 0
    return coeff, const


def _eval_linear(expr: str, x_value: int) -> Fraction | None:
    parsed = _parse_linear(expr)
    if parsed is None:
        return None
    slope, intercept = parsed
    return Fraction(slope * x_value + intercept, 1)


def _parse_quadratic(expr: str) -> tuple[int, int, int] | None:
    compact = expr.replace(" ", "")
    if compact == "0":
        return (0, 0, 0)
    if compact[0] not in "+-":
        compact = "+" + compact
    terms = re.findall(r"([+-])([^+-]+)", compact)
    coeffs = {"x^2": 0, "x": 0, "": 0}
    for sign, body in terms:
        multiplier = -1 if sign == "-" else 1
        if body.endswith("x^2"):
            raw = body.removesuffix("x^2")
            coeffs["x^2"] += multiplier * (_parse_int(raw) if raw else 1)
        elif body.endswith("x"):
            raw = body.removesuffix("x")
            coeffs["x"] += multiplier * (_parse_int(raw) if raw else 1)
        elif re.fullmatch(r"\d[\d,]*", body):
            coeffs[""] += multiplier * _parse_int(body)
        else:
            return None
    return coeffs["x^2"], coeffs["x"], coeffs[""]


def _parse_polynomial(expr: str) -> tuple[int, ...] | None:
    compact = expr.strip().replace(" ", "").replace("−", "-")
    if compact == "0":
        return (0,)
    if not compact or compact[0] not in "+-":
        compact = "+" + compact
    terms = re.findall(r"([+-])([^+-]+)", compact)
    if not terms:
        return None
    coeffs: dict[int, int] = {}
    for sign, body in terms:
        multiplier = -1 if sign == "-" else 1
        if "x" in body:
            raw, _, power_text = body.partition("x")
            if raw == "":
                coeff = 1
            elif re.fullmatch(r"\d[\d,]*", raw):
                coeff = _parse_int(raw)
            else:
                return None
            if power_text == "":
                power = 1
            elif power_text.startswith("^") and re.fullmatch(r"\^\d+", power_text):
                power = int(power_text[1:])
            else:
                return None
        elif re.fullmatch(r"\d[\d,]*", body):
            coeff = _parse_int(body)
            power = 0
        else:
            return None
        coeffs[power] = coeffs.get(power, 0) + multiplier * coeff
    degree = max(coeffs)
    return tuple(coeffs.get(power, 0) for power in range(degree, -1, -1))


def _coeffs_from_roots(roots: tuple[int, ...]) -> tuple[int, ...]:
    coeffs = (1,)
    for root in roots:
        next_coeffs = [0] * (len(coeffs) + 1)
        for index, coefficient in enumerate(coeffs):
            next_coeffs[index] += coefficient
            next_coeffs[index + 1] -= root * coefficient
        coeffs = tuple(next_coeffs)
    return coeffs


def _norm13(text: str) -> str:
    """Normalize a trace_dsl line to ASCII for the stage-13 recompute checkers."""
    return (
        text.replace("−", "-")
        .replace("≤", "<=")
        .replace("≥", ">=")
        .replace("²", "^2")
        .replace("³", "^3")
        .replace("⁴", "^4")
        .replace("·", "*")
        .replace("←", "<-")
        .replace("→", "->")
    )


def _eval_bivar(expr: str, xv: int, yv: int) -> int | None:
    """Evaluate a small bivariate integer polynomial (``3x^3+5xy^2`` style)."""
    e = expr.replace(" ", "")
    if not e:
        return None
    if e[0] not in "+-":
        e = "+" + e
    total = 0
    for sign, body in re.findall(r"([+-])([^+-]+)", e):
        s = -1 if sign == "-" else 1
        m = re.fullmatch(r"(\d*)(?:x(?:\^(\d+))?)?(?:y(?:\^(\d+))?)?", body)
        if m is None:
            return None
        coef = int(m.group(1)) if m.group(1) else 1
        xp = (int(m.group(2)) if m.group(2) else 1) if "x" in body else 0
        yp = (int(m.group(3)) if m.group(3) else 1) if "y" in body else 0
        total += s * coef * (xv ** xp) * (yv ** yp)
    return total


def _parse_two_var_quadratic(expr: str) -> tuple[int, int, int] | None:
    """Return (coeff_x, coeff_y, constant) for ``x^2+bx+y^2+cy+d`` style forms."""
    compact = expr.replace(" ", "")
    if not compact or compact[0] not in "+-":
        compact = "+" + compact
    bx = by = c0 = 0
    for sign, body in re.findall(r"([+-])([^+-]+)", compact):
        mul = -1 if sign == "-" else 1
        if body.endswith("x^2") or body.endswith("y^2"):
            continue
        if body.endswith("x"):
            raw = body[:-1]
            bx += mul * (_parse_int(raw) if raw else 1)
        elif body.endswith("y"):
            raw = body[:-1]
            by += mul * (_parse_int(raw) if raw else 1)
        elif re.fullmatch(r"\d[\d,]*", body):
            c0 += mul * _parse_int(body)
        else:
            return None
    return bx, by, c0


def _poly_eval(coeffs: tuple[int, ...], r: int) -> int:
    """Evaluate a polynomial (coeffs high-degree first) at integer r."""
    val = 0
    for co in coeffs:
        val = val * r + co
    return val


def _integer_roots(coeffs: tuple[int, ...]) -> list[int]:
    """Distinct integer roots by bounded search (robust when the constant is 0)."""
    bound = max((abs(c) for c in coeffs), default=1)
    bound = min(bound, 500) + 1
    return sorted(r for r in range(-bound, bound + 1) if _poly_eval(coeffs, r) == 0)


def _iset(roots) -> str:
    return "{" + ",".join(str(v) for v in sorted(set(roots))) + "}"


def _check_stage12_expansion(problem: Problem, lines: tuple[str, ...], _trace_report) -> OracleCertification | None:
    stage = str(problem.stage)
    given = _line(lines, "given:")
    if given is None or not stage.startswith("12."):
        return None

    expected: Fraction | str | None = None
    evidence = given
    level = CertificationLevel.C2_PROOF_LEAF
    # 2026-07-19 grammar rewrite (band A): new concrete given/goal surfaces.
    g = _norm13(given)
    goal = _norm13(_line(lines, "goal:") or "")

    # ---- 12.1-12.8 (strategy_advanced.py) recompute from given/goal ----
    if stage in ("12.1", "12.2"):
        m = re.search(r"given: (.+)=0", g)
        poly = _parse_polynomial(m.group(1)) if m else None
        if poly is None:
            return _unknown("algebra_12_1_2", "polynomial equation was not parseable")
        expected = _iset(_integer_roots(poly))
    elif stage == "12.3":
        m = re.search(r"roots of (.+?)=0", g)
        tm = re.search(r"\(a([+-]\d+)\)", g.replace("α", "a")) or re.search(r"\(.?([+-]\d+)\)\(", goal)
        poly = _parse_polynomial(m.group(1)) if m else None
        if poly is None or len(poly) != 3 or tm is None:
            return _unknown("algebra_12_3", "shifted-product trace was not parseable")
        b, c = poly[1], poly[2]
        t_shift = int(tm.group(1))
        expected = Fraction(c + t_shift * (-b) + t_shift * t_shift)
    elif stage == "12.4":
        sm = re.search(r"x\+y=(-?\d+)", g)
        pm = re.search(r"xy=(-?\d+)", g)
        if sm is None or pm is None:
            return _unknown("algebra_12_4", "symmetric data was not parseable")
        s, p = int(sm.group(1)), int(pm.group(1))
        expected = Fraction(s * s - 4 * p) if "(x-y)" in goal else Fraction(s ** 3 - 3 * p * s)
    elif stage == "12.5":
        m = re.search(r"\(m([+-]\d+)\)x = (.+)", g)
        if m is None:
            return _unknown("algebra_12_5", "parameter-cases trace was not parseable")
        m0 = -int(m.group(1))  # (m-3) -> m0=3 ; (m+2) -> m0=-2
        cm = re.search(r"m\^2([+-]\d+)?", m.group(2))
        const = int(cm.group(1)) if cm and cm.group(1) else 0
        boundary_val = m0 * m0 + const
        div = f"m−{m0}" if m0 > 0 else f"m+{-m0}"
        if boundary_val == 0:  # rhs = m^2 - m0^2, factorable -> generic x = m+m0
            xval = f"m+{m0}" if m0 > 0 else f"m−{-m0}"
            exp = f"m≠{m0}: x={xval}; m={m0}: all x"
        else:  # rhs = m^2 + k -> boundary has no solution
            k = boundary_val - m0 * m0
            exp = f"m≠{m0}: x=(m²+{k})/({div}); m={m0}: no solution"
        if problem.answer.strip() == exp:
            return _verified("algebra_12_5", f"parameter case-split recomputed (rhs(m={m0})={boundary_val})", level=CertificationLevel.C2_PROOF_LEAF, details=(given,))
        return _refuted("algebra_12_5", f"case-split answer {problem.answer!r} != {exp!r}", details=(given,))
    elif stage == "12.6":
        m = re.search(r"(\d+)/\(√(\d+)\+√(\d+)\)", given)
        if m is None:
            return _unknown("algebra_12_6", "rationalization trace was not parseable")
        n, a, b = int(m.group(1)), int(m.group(2)), int(m.group(3))
        d = a - b
        if d <= 0:
            return _refuted("algebra_12_6", "conjugate denominator is not positive")
        if n % d == 0:
            coeff = n // d
            exp = f"√{a}−√{b}" if coeff == 1 else f"{coeff}(√{a}−√{b})"
        else:
            exp = f"{n}(√{a}−√{b})/{d}"
        if problem.answer.strip() == exp:
            return _verified("algebra_12_6", "rationalized form independently recomputed", level=CertificationLevel.C2_PROOF_LEAF, details=(given,))
        return _refuted("algebra_12_6", f"rationalized form {problem.answer!r} != {exp!r}", details=(given,))
    elif stage == "12.7":
        m = re.search(r"P\(x\)=(.+)", g)
        poly = _parse_polynomial(m.group(1)) if m else None
        if poly is None:
            return _unknown("algebra_12_7", "cubic was not parseable")
        roots = _integer_roots(poly)
        if problem.problem_type == "root_multiplicity_taxonomy":
            deriv = tuple(co * (len(poly) - 1 - i) for i, co in enumerate(poly[:-1]))
            doubles = [r for r in roots if _poly_eval(deriv, r) == 0]
            simples = [r for r in roots if r not in doubles]
            if len(doubles) != 1 or len(simples) != 1:
                return _unknown("algebra_12_7", "multiplicity structure was not a double+simple cubic")
            expected = f"{doubles[0]} multiplicity 2; {simples[0]} multiplicity 1"
        else:
            expected = _iset(roots)
    elif stage == "12.8":
        sm = re.search(r"x\+1/x=(-?\d+)", g)
        if sm is None:
            return _unknown("algebra_12_8", "reciprocal-identity trace was not parseable")
        s = int(sm.group(1))
        expected = Fraction(s ** 3 - 3 * s) if "x^3" in goal else Fraction(s * s - 2)
    elif stage == "12.9":
        m = re.search(r"\(x\+1\)\(([+-]?\d+)x\+(\d+)\)([+-]\d+)?", g)
        if m is None:
            return _unknown("algebra_12_9", "coefficient-comparison trace was not parseable")
        a, b = int(m.group(1)), int(m.group(2))
        c = int(m.group(3)) if m.group(3) else 0
        expected = Fraction(2 * a + 2 * b + c)  # A+B+C = a+(a+b)+(b+c) = P(1)
    elif stage == "12.10":
        m = re.search(r"P\(x\)=([+-]?\d+)x\^2([+-]\d+)?x([+-]\d+)?, divisor x([+-]\d+)", g)
        if m is None:
            return _unknown("algebra_12_10", "remainder trace was not parseable")
        a = int(m.group(1))
        b = int(m.group(2) or 0)
        c = int(m.group(3) or 0)
        root = -int(m.group(4))  # divisor x-r has root r; x+5 has root -5
        expected = Fraction(a * root * root + b * root + c)
    elif stage == "12.11":
        if "a=0" in g:
            expected = "linear"
        else:
            m = re.search(r"([+-]?\d+)x\^2([+-]\d+)?x([+-]\d+)?=0", g)
            if m is None:
                return _unknown("algebra_12_11", "root-taxonomy equation was not parseable")
            a = int(m.group(1))
            b = int(m.group(2) or 0)
            c = int(m.group(3) or 0)
            disc = b * b - 4 * a * c
            expected = "repeated" if disc == 0 else "two_real" if disc > 0 else "no_real"
        level = CertificationLevel.C1_ANSWER_ORACLE
    elif stage == "12.12":
        m = re.search(r"root z=([+-]?\d+)([+-]\d+)i", g)
        if m is None:
            return _unknown("algebra_12_12", "conjugate-root trace was not parseable")
        p, q_im = int(m.group(1)), int(m.group(2))
        c_coeff, b_coeff = p * p + q_im * q_im, -2 * p
        if "constant coefficient" in goal:
            expected = Fraction(c_coeff)
        elif "linear coefficient" in goal:
            expected = Fraction(b_coeff)
        else:
            expected = Fraction(1 + b_coeff + c_coeff)
    elif stage == "12.13":
        m = re.search(r"u_0=([+-]?\d+), u_\(k\+1\)=u_k([+-]\d+)", g)
        nm = re.search(r"u_(\d+)", goal)
        if m is None or nm is None:
            return _unknown("algebra_12_13", "recurrence state was not parseable")
        first, diff, n = int(m.group(1)), int(m.group(2)), int(nm.group(1))
        expected = Fraction(first + n * diff)
    elif stage == "12.14":
        m = re.search(r"([+-]?\d+)t\^2\+m([+-]\d+)?=0, root t=([+-]?\d+)", g)
        if m is None:
            return _unknown("algebra_12_14", "parameter-locus equation was not parseable")
        a, c, root = int(m.group(1)), int(m.group(2) or 0), int(m.group(3))
        expected = Fraction(-(a * root * root) - c)
    elif stage == "12.15":
        m = re.search(r"start ([+-]?\d+), target ([+-]?\d+)", g)
        if m is None:
            return _unknown("algebra_12_15", "invariant move trace was not parseable")
        start, finish = int(m.group(1)), int(m.group(2))
        diff = finish - start
        expected = Fraction(abs(diff) // 2) if diff % 2 == 0 else "blocked"
    elif stage == "12.16":
        m = re.search(r"r\+s=([+-]?\d+), rs=([+-]?\d+)", g)
        if m is None:
            return _unknown("algebra_12_16", "Vieta symmetric data was not parseable")
        sum_roots, product = int(m.group(1)), int(m.group(2))
        sq = sum_roots * sum_roots - 2 * product  # r^2+s^2
        expected = Fraction(sq * sq - 2 * product * product)  # r^4+s^4
    else:
        return None

    return _answer_result(id=f"algebra_{stage.replace('.', '_')}", problem=problem, expected=expected, level=level, evidence=evidence)


def _check_stage13_strategy(problem: Problem, lines: tuple[str, ...], _trace_report) -> OracleCertification | None:
    if not str(problem.stage).startswith("13."):
        return None
    problem_type = problem.problem_type
    given = _line(lines, "given:")
    goal = _line(lines, "goal:")
    if given is None or goal is None:
        return None

    expected: Fraction | str | None = None
    evidence = f"{given}; {goal}"

    # 2026-07-19 grammar rewrite (band A): the stage-13 problem_type surfaces are
    # now given:/eq_iff:/eval: (trace_dsl). Each checker recomputes the answer
    # independently of the trace's own arithmetic; the AM-GM/rearrangement/
    # square-extremum checkers additionally REFUTE a wrong witness / wrong pairing.
    g = _norm13(given)
    eqiff = _norm13(_line(lines, "eq_iff:") or "")

    if problem_type == "positive_reciprocal_minimum":
        match = re.search(r"f\(x\)=x\+([\d,]+)/x", g)
        witness = re.search(r"->\s*x=([\d,]+)", eqiff)
        if match is None or witness is None:
            return _unknown("ineq_am_gm_reciprocal", "AM-GM reciprocal trace was not parseable")
        k, m = _parse_int(match.group(1)), _parse_int(witness.group(1))
        if m * m != k:
            return _refuted("ineq_am_gm_reciprocal", "AM-GM equality witness does not square to reciprocal coefficient")
        expected = Fraction(2 * m)
    elif problem_type == "weighted_am_gm_minimum":
        match = re.search(r"f\(x\)=2x\+([\d,]+)/x\^2", g)
        witness = re.search(r"->\s*x=([\d,]+)", eqiff)
        if match is None or witness is None:
            return _unknown("ineq_am_gm_weighted", "weighted AM-GM trace was not parseable")
        k, m = _parse_int(match.group(1)), _parse_int(witness.group(1))
        if m ** 3 != k:
            return _refuted("ineq_am_gm_weighted", "weighted AM-GM equality witness does not cube to reciprocal-square coefficient")
        expected = Fraction(3 * m)
    elif problem_type == "ratio_pair_minimum":
        match = re.search(r"f=x/y\+y/x\+([\d,]+)", g)
        if match is None:
            return _unknown("ineq_am_gm_ratio", "ratio-pair AM-GM trace was not parseable")
        expected = Fraction(_parse_int(match.group(1)) + 2)
    elif problem_type in {"weighted_two_variable_minimum", "three_variable_engel_minimum"}:
        total_match = re.search(r"x\+y(?:\+z)?=([+-]?\d[\d,]*)", g)
        weights = tuple(_parse_int(v) for v in re.findall(r"[xyz]\^2/([+-]?\d[\d,]*)", g))
        if total_match is None or not weights:
            return _unknown("ineq_cauchy_engel", "Cauchy/Engel trace was not parseable")
        total = _parse_int(total_match.group(1))
        expected = Fraction(total * total, sum(weights))
    elif problem_type in {"max_pairing", "min_pairing"}:
        triples = re.findall(r"\(([-\d, ]+)\)", g)
        if len(triples) < 2:
            return _unknown("ineq_rearrangement", "rearrangement triples were not parseable")
        left = tuple(_parse_int(v) for v in triples[0].split(","))
        right = tuple(_parse_int(v) for v in triples[1].split(","))
        if len(left) != len(right):
            return _unknown("ineq_rearrangement", "rearrangement triples have unequal length")
        products = [sum(a * b for a, b in zip(left, perm, strict=True)) for perm in itertools.permutations(right)]
        expected = Fraction(max(products) if problem_type == "max_pairing" else min(products))
    elif problem_type == "linear_endpoint_bound":
        parsed_interval = _ints(rf"({_NUM})<=x<=({_NUM})", g)
        expr_match = re.search(r"f\(x\)=(.+)$", g)
        if parsed_interval is None or expr_match is None:
            return _unknown("ineq_monotonic_linear", "linear endpoint trace was not parseable")
        parsed_linear = _parse_linear(expr_match.group(1))
        if parsed_linear is None:
            return _unknown("ineq_monotonic_linear", "linear expression was not parseable")
        slope, intercept = parsed_linear
        left, right = parsed_interval
        endpoint = right if slope > 0 else left
        expected = Fraction(slope * endpoint + intercept)
    elif problem_type == "negative_reciprocal_endpoint":
        parsed_interval = _ints(rf"({_NUM})<=x<=({_NUM})", g)
        if parsed_interval is None:
            return _unknown("ineq_negative_reciprocal", "negative reciprocal interval was not parseable")
        left, right = parsed_interval
        if not (left <= right < 0):
            return _refuted("ineq_negative_reciprocal", "negative reciprocal domain is not a negative interval")
        expected = Fraction(1, left)
    elif problem_type == "fixed_sum_square_minimum":
        count = 3 if "x+y+z" in g else 2
        parsed = _ints(rf"x\+y(?:\+z)?=({_NUM})", g)
        if parsed is None:
            return _unknown("ineq_equality_square", "fixed-sum square trace was not parseable")
        expected = Fraction(parsed[0] * parsed[0], count)
    elif problem_type == "fixed_sum_product_maximum":
        parsed = _ints(rf"x\+y=({_NUM})", g)
        if parsed is None:
            return _unknown("ineq_symmetric_product", "fixed-sum product trace was not parseable")
        expected = Fraction(parsed[0] * parsed[0], 4)
    elif problem_type == "uvw_pairwise_sum_maximum":
        parsed = _ints(rf"x\+y\+z=({_NUM})", g)
        if parsed is None:
            return _unknown("ineq_symmetric_pairwise", "UVW pairwise-sum trace was not parseable")
        expected = Fraction(parsed[0] * parsed[0], 3)
    elif problem_type == "absolute_value_interval_maximum":
        interval = _ints(rf"({_NUM})<=x<=({_NUM})", g)
        abs_match = re.search(r"f\(x\)=\|x([+-]\d[\d,]*)?\|", g)
        if interval is None or abs_match is None:
            return _unknown("ineq_abs_interval", "absolute-value interval trace was not parseable")
        left, right = interval
        # |x-3| => center +3 ; |x+3| => center -3 ; |x| => 0
        center = -_parse_int(abs_match.group(1)) if abs_match.group(1) else 0
        expected = Fraction(max(abs(left - center), abs(right - center)))
    elif problem_type in {"completed_square_minimum", "completed_square_maximum"}:
        expr_match = re.search(r"f\(x\)=(.+)$", g)
        poly = _parse_quadratic(expr_match.group(1)) if expr_match else None
        if poly is None or poly[0] == 0:
            return _unknown("ineq_square_extremum", "completed-square quadratic was not parseable")
        a, b, c = poly
        # vertex value = c - b^2/(4a); a=+1 (min) => c - b^2/4, a=-1 (max) => c + b^2/4
        expected = Fraction(4 * a * c - b * b, 4 * a)
    elif problem_type == "sos_two_variable_minimum":
        expr_match = re.search(r"f=(.+)$", g)
        parsed_sos = _parse_two_var_quadratic(expr_match.group(1)) if expr_match else None
        if parsed_sos is None:
            return _unknown("ineq_square_extremum", "sum-of-squares quadratic was not parseable")
        bx, by, c0 = parsed_sos
        expected = Fraction(c0) - Fraction(bx * bx, 4) - Fraction(by * by, 4)
    elif str(problem.stage) == "13.9":
        # weighted AM-GM: min = 2√(a·k) [additive] or 2√(a·P) [product-constraint].
        m = re.search(r"f\(x\)=(\d+)x\+(\d+)/x", g)
        if m is not None:
            a, k = int(m.group(1)), int(m.group(2))
            prod = a * k
        else:
            m = re.search(r"xy=(\d+), f=(\d+)x\+y", g)
            if m is None:
                return _unknown("ineq_expansion_weighted_amgm", "stage 13.9 weighted AM-GM was not parseable")
            a, prod = int(m.group(2)), int(m.group(1)) * int(m.group(2))
        root = math.isqrt(prod)
        if root * root != prod:
            return _refuted("ineq_expansion_weighted_amgm", "weighted AM-GM product is not a perfect square")
        expected = Fraction(2 * root)
    elif str(problem.stage) == "13.10":
        m = re.search(r"a=(-?\d+), b=(-?\d+), x=(-?\d+), y=(-?\d+)", g)
        if m is None:
            return _unknown("ineq_expansion_cauchy_gap", "stage 13.10 Cauchy gap was not parseable")
        a, b, x, y = (int(v) for v in m.groups())
        if x == 0 or y == 0:
            return _refuted("ineq_expansion_cauchy_gap", "Cauchy gap denominator is zero")
        expected = (Fraction(a * a, x) + Fraction(b * b, y)) * (x + y) - (a + b) ** 2
    elif str(problem.stage) == "13.11":
        m = re.search(r"p=(-?\d+), q=(-?\d+)", g)
        if m is None:
            return _unknown("ineq_expansion_jensen_gap", "stage 13.11 Jensen gap was not parseable")
        p, q_pt = int(m.group(1)), int(m.group(2))
        expected = Fraction((q_pt - p) ** 2, 4)
    elif str(problem.stage) == "13.12":
        m = re.search(r"\(x,y,z\)=\((-?\d+),(-?\d+),(-?\d+)\)", g)
        if m is None:
            return _unknown("ineq_expansion_schur", "stage 13.12 Schur value was not parseable")
        x, y, z = (int(v) for v in m.groups())
        expected = Fraction(x * (x - y) * (x - z) + y * (y - x) * (y - z) + z * (z - x) * (z - y))
    elif str(problem.stage) == "13.13":
        m = re.search(r"\(a,b,c\)=\((-?\d+),(-?\d+),(-?\d+)\)", g)
        if m is None:
            return _unknown("ineq_expansion_sos", "stage 13.13 SOS value was not parseable")
        a, b, c = (int(v) for v in m.groups())
        expected = Fraction(a * a + b * b + c * c - a * b - b * c - c * a)
    elif str(problem.stage) == "13.14":
        m = re.search(r"f\(x,y\)=(.+?), test \((-?\d+),(-?\d+)\), scale t=(\d+)", g)
        if m is None:
            return _unknown("ineq_expansion_homogeneity", "stage 13.14 homogeneity test was not parseable")
        expr_s, p, q_pt, t = m.group(1), int(m.group(2)), int(m.group(3)), int(m.group(4))
        fpq = _eval_bivar(expr_s, p, q_pt)
        ftq = _eval_bivar(expr_s, t * p, t * q_pt)
        if fpq is None or ftq is None:
            return _unknown("ineq_expansion_homogeneity", "stage 13.14 polynomial was not parseable")
        degree: str | None = None
        for d in (1, 2, 3):
            if fpq != 0 and ftq == fpq * t ** d:
                degree = str(d)
                break
        expected = degree if degree is not None else "not homogeneous"
    elif str(problem.stage) == "13.15":
        m = re.search(r"\(x,y\)=\((-?\d+),(-?\d+)\)", g)
        if m is None:
            return _unknown("ineq_expansion_slack", "stage 13.15 slack audit was not parseable")
        x, y = int(m.group(1)), int(m.group(2))
        expected = Fraction((x - y) ** 2, 4)
    elif str(problem.stage) == "13.16":
        route = _norm13(_line(lines, "route:") or "").replace("route:", "").strip()
        if route == "am_gm":
            m = re.search(r"target min x\+(\d+)/x", g)
            if m is None:
                return _unknown("ineq_expansion_recognition", "stage 13.16 am_gm target was not parseable")
            k = int(m.group(1))
            root = math.isqrt(k)
            if root * root != k:
                return _refuted("ineq_expansion_recognition", "am_gm reciprocal coefficient is not a perfect square")
            expected = f"am_gm: {2 * root}"
        elif route == "engel":
            m = re.search(r"x\+y=(\d+), target min x\^2/(\d+)\+y\^2/(\d+)", g)
            if m is None:
                return _unknown("ineq_expansion_recognition", "stage 13.16 engel target was not parseable")
            s, a, b = (int(v) for v in m.groups())
            val = Fraction(s * s, a + b)
            expected = f"engel: {_fmt_fraction(val)}"
        elif route == "sq_nonneg":
            m = re.search(r"target min (.+)$", g)
            poly = _parse_quadratic(m.group(1)) if m else None
            if poly is None or poly[0] == 0:
                return _unknown("ineq_expansion_recognition", "stage 13.16 sq_nonneg target was not parseable")
            a, bb, cc = poly
            vertex = Fraction(4 * a * cc - bb * bb, 4 * a)
            expected = f"sq_nonneg: {_fmt_fraction(vertex)}"
        else:
            return _unknown("ineq_expansion_recognition", "stage 13.16 route was not recognized")
    else:
        return None

    return _answer_result(
        id=f"ineq_{str(problem.stage).replace('.', '_')}_{problem_type}",
        problem=problem,
        expected=expected,
        level=CertificationLevel.C2_PROOF_LEAF,
        evidence=evidence,
    )


def _check_stage14_strategy(problem: Problem, lines: tuple[str, ...], _trace_report) -> OracleCertification | None:
    if not str(problem.stage).startswith("14."):
        return None
    problem_type = problem.problem_type
    given = _line(lines, "given:")
    goal = _line(lines, "goal:")
    if given is None or goal is None:
        return None

    # 2026-07-19 grammar rewrite (band A): normalize UTF-8 (minus/arrow/≥) to
    # ASCII so the recompute regexes below work against trace_dsl traces.
    given = _norm13(given)
    goal = _norm13(goal)
    expected: Fraction | str | None = None
    evidence = f"{given}; {goal}"

    if problem_type in ("zero_reveals_constant", "integer_codomain_check"):
        match = re.search(r"f\(x\)\+f\(0\)=x([+-]\d[\d,]*)?", given)
        if match is None:
            return _unknown("fe_identity_value", "identity-value FE trace was not parseable")
        constant = _parse_int(match.group(1)) if match.group(1) else 0
        if problem_type == "integer_codomain_check" and constant % 2 != 0:
            expected = "no integer solution"
        else:
            expected = Fraction(constant, 2)
    elif problem_type == "positive_domain_legality":
        match = re.search(r"f\(x\)\+f\(1\)=x([+-]\d[\d,]*)?", given)
        if match is None:
            return _unknown("fe_positive_domain_legality", "positive-domain identity trace was not parseable")
        constant = _parse_int(match.group(1)) if match.group(1) else 0
        expected = Fraction(1 + constant, 2)
    elif problem_type == "two_anchor_linear_value":
        anchors = re.search(rf"f\(({_NUM})\)=({_NUM}), f\(({_NUM})\)=({_NUM})", given)
        target = _ints(rf"f\(({_NUM})\)", goal)
        if anchors is None or target is None:
            return _unknown("fe_two_anchor", "two-anchor affine trace was not parseable")
        a, fa, b, fb = (_parse_int(anchors.group(i)) for i in range(1, 5))
        if b == a:
            return _refuted("fe_two_anchor", "two anchors share an input")
        slope = Fraction(fb - fa, b - a)
        expected = Fraction(fa) + slope * (target[0] - a)
    elif problem_type == "backward_shift_legality":
        parsed = _ints(rf"f\(x\)-f\(x-1\)=({_NUM}), f\(0\)=({_NUM})", given)
        target = _ints(r"f\(-({NUM})\)".replace("{NUM}", _NUM), goal)
        if parsed is None or target is None:
            return _unknown("fe_backward_shift", "backward-shift trace was not parseable")
        delta, start = parsed
        expected = Fraction(start - target[0] * delta)
    elif problem_type == "shift_difference_telescopes":
        parsed = _ints(rf"f\(0\)=({_NUM}), f\(x\+1\)-f\(x\)=({_NUM})", given)
        target = _ints(rf"f\(({_NUM})\)", goal)
        if parsed is None or target is None:
            return _unknown("fe_telescoping", "telescoping FE trace was not parseable")
        start, delta = parsed
        expected = Fraction(start + target[0] * delta)
    elif problem_type == "surjective_missing_preimage":
        facts = {int(arg): int(value) for arg, value in re.findall(r"f\(([0-2])\)=([0-2])", given)}
        target = _ints(rf"f\(({_NUM})\)", goal)
        if target is None or len(facts) != 2:
            return _unknown("fe_surjective_table", "surjective finite-table trace was not parseable")
        missing_outputs = sorted({0, 1, 2} - set(facts.values()))
        missing_inputs = sorted({0, 1, 2} - set(facts))
        if len(missing_outputs) != 1 or target[0] not in missing_inputs:
            return _refuted("fe_surjective_table", "surjective finite-table data is inconsistent")
        expected = Fraction(missing_outputs[0])
    elif problem_type == "bijective_inverse_lookup":
        facts = {int(arg): int(value) for arg, value in re.findall(r"f\(([0-2])\)=([0-2])", given)}
        target = _ints(r"f\(x\)=([0-2])", goal)
        if target is None or len(facts) != 3:
            return _unknown("fe_bijective_inverse_lookup", "bijective inverse lookup trace was not parseable")
        preimages = [arg for arg, value in facts.items() if value == target[0]]
        if len(preimages) != 1:
            return _refuted("fe_bijective_inverse_lookup", "finite table does not have a unique preimage")
        expected = Fraction(preimages[0])
    elif problem_type == "injective_collapse":
        match = re.search(r"f\(([^()]*)\)=f\(([^()]*)\)", given)
        if match is None:
            return _unknown("fe_injective_collapse", "injective equation was not parseable")
        left = _parse_linear(match.group(1))
        right = _parse_linear(match.group(2))
        if left is None or right is None or left[0] == right[0]:
            return _unknown("fe_injective_collapse", "injective affine sides were not parseable or unique")
        expected = Fraction(left[1] - right[1], right[0] - left[0])
    elif problem_type == "odd_function_negation":
        if "goal: find f(0)" in goal:
            expected = Fraction(0)
        else:
            parsed = _ints(rf"f\(({_NUM})\)=({_NUM})", given)
            if parsed is None:
                return _unknown("fe_odd_negation", "odd-function trace was not parseable")
            expected = Fraction(-parsed[1])
    elif problem_type == "additive_integer_value":
        parsed = _ints(rf"f\(1\)=({_NUM})", given)
        target = _ints(rf"f\(({_NUM})\)", goal)
        if parsed is None or target is None:
            return _unknown("fe_additive_integer", "additive integer trace was not parseable")
        expected = Fraction(parsed[0] * target[0])
    elif problem_type == "zero_from_additivity":
        if "f(a+b)=f(a)+f(b)" not in given or "f(0)" not in goal:
            return _unknown("fe_zero_from_additivity", "additive-zero trace was not parseable")
        expected = Fraction(0)
    elif problem_type == "nonzero_f0_forced":
        parsed = _ints(rf"f\(1\)=({_NUM}) != 0", given)
        if parsed is None or parsed[0] == 0:
            return _refuted("fe_nonzero_f0", "nonzero f(1) premise is missing or false")
        expected = Fraction(1)
    elif problem_type == "multiplicative_from_addition":
        parsed = _ints(rf"f\(1\)=({_NUM})", given)
        target = _ints(rf"f\(({_NUM})\)", goal)
        if parsed is None or target is None or target[0] < 0:
            return _unknown("fe_multiplicative_repetition", "multiplicative repetition trace was not parseable")
        expected = Fraction(parsed[0] ** target[0])
    elif problem_type == "zero_solution_degeneracy":
        parsed = _ints(rf"f\(1\)=({_NUM})", given)
        target = _ints(rf"f\(({_NUM})\)", goal)
        if parsed is None or target is None or target[0] <= 0:
            return _unknown("fe_zero_solution_degeneracy", "multiplicative zero-degeneracy trace was not parseable")
        expected = Fraction(parsed[0] ** target[0])
    elif problem_type == "compose_two_tables":
        tables = _parse_tables(given)
        target = _ints(rf"g\(({_NUM})\)", goal)
        if target is None or "f" not in tables or "g" not in tables:
            return _unknown("fe_compose_table", "composition table trace was not parseable")
        middle = tables["g"].get(target[0])
        expected_value = None if middle is None else tables["f"].get(middle)
        if expected_value is None:
            return _refuted("fe_compose_table", "composition leaves the finite table domain")
        expected = Fraction(expected_value)
    elif problem_type == "inverse_table_lookup":
        tables = _parse_tables(given)
        target = _ints(rf"f\(x\)=({_NUM})", goal)
        if target is None or "f" not in tables:
            return _unknown("fe_inverse_table_lookup", "inverse finite-table trace was not parseable")
        preimages = [arg for arg, value in tables["f"].items() if value == target[0]]
        if len(preimages) != 1:
            return _refuted("fe_inverse_table_lookup", "finite inverse lookup is not unique")
        expected = Fraction(preimages[0])
    elif problem_type in {"iterate_finite_table", "fixed_point_orbit"}:
        tables = _parse_tables(given)
        target = _ints(rf"f\^({_NUM})\(({_NUM})\)", goal)
        if target is None or "f" not in tables:
            return _unknown("fe_iterate_table", "finite iterate trace was not parseable")
        k, value = target
        table = tables["f"]
        for _ in range(k):
            if value not in table:
                return _refuted("fe_iterate_table", "iteration leaves the finite table domain")
            value = table[value]
        expected = Fraction(value)
    elif problem_type == "piecewise_branch_value":
        match = re.search(r"f\(x\)=(.*?) \(x<0\), f\(x\)=(.*?) \(x>=0\)", given)
        target = _ints(rf"f\(({_NUM})\)", goal)
        if match is None or target is None:
            return _unknown("fe_piecewise_value", "piecewise value trace was not parseable")
        rule = match.group(1) if target[0] < 0 else match.group(2)
        expected = _eval_linear(rule, target[0])
        if expected is None:
            return _unknown("fe_piecewise_value", "piecewise branch expression was not parseable")
    elif problem_type == "domain_gap_reject":
        if "x<0" not in given or "x>0" not in given or "f(0)" not in goal:
            return _unknown("fe_domain_gap_reject", "domain-gap trace was not parseable")
        expected = "undefined"
    elif problem_type == "piecewise_continuity_parameter":
        # boundary moved off 0: continuity at a forces c = left(a) - right_slope*a.
        match = re.search(rf"f\(x\)=(.*?) \(x<({_NUM})\), f\(x\)=({_NUM})x\+c", given)
        if match is None:
            return _unknown("fe_piecewise_continuity", "piecewise continuity trace was not parseable")
        boundary = _parse_int(match.group(2))
        right_slope = _parse_int(match.group(3))
        left_at = _eval_linear(match.group(1), boundary)
        if left_at is None:
            return _unknown("fe_piecewise_continuity", "left branch was not parseable")
        expected = left_at - right_slope * boundary
    elif problem_type in {"linear_function_unique", "affine_degeneracy_branch"}:
        if "only datum" in given:
            expected = "not unique"
        else:
            match = re.search(
                rf"f (?:is )?(?:linear|affine), f\(({_NUM})\)=({_NUM}), f\(({_NUM})\)=({_NUM})", given
            )
            target = _ints(rf"f\(({_NUM})\)", goal)
            if match is None or target is None:
                return _unknown("fe_affine_unique", "affine uniqueness trace was not parseable")
            t0, v0, t1, v1 = (_parse_int(match.group(i)) for i in range(1, 5))
            if t1 == t0:
                expected = "not unique" if v1 == v0 else "no affine solution"
            else:
                slope = Fraction(v1 - v0, t1 - t0)
                expected = Fraction(v0) + slope * (target[0] - t0)
    elif str(problem.stage) == "14.9":
        # two-variable substitution: f(x+y)=f(x)+c*y, f(0)=f0 => f(q)=f0+c*q.
        m = re.search(r"f\(x\+y\)=f\(x\)\+(\d+)y", given)
        f0m = re.search(rf"f\(0\)=({_NUM})", given)
        q = _ints(rf"f\(({_NUM})\)", goal)
        if m is None or f0m is None or q is None:
            return _unknown("fe_expansion_substitution", "stage 14.9 substitution trace was not parseable")
        expected = Fraction(_parse_int(f0m.group(1)) + int(m.group(1)) * q[0])
    elif str(problem.stage) == "14.10":
        table = {int(a): int(v) for a, v in re.findall(r"f\(([0-2])\)=([0-2])", given)}
        target = _ints(r"f\(t\)=([0-2])", goal)
        if len(table) != 3 or target is None:
            return _unknown("fe_expansion_preimage", "stage 14.10 preimage trace was not parseable")
        preimages = sorted(a for a, v in table.items() if v == target[0])
        expected = str(preimages[0]) if len(preimages) == 1 else "no preimage"
    elif str(problem.stage) == "14.11":
        # additive FE: only the linear candidate f(x)=s*x survives; f(q)=s*q.
        sm = re.search(rf"candidates f\(x\)=({_NUM})x", given)
        q = _ints(r"survivor at ({NUM})".replace("{NUM}", _NUM), goal)
        if sm is None or q is None:
            return _unknown("fe_expansion_degeneracy", "stage 14.11 candidate trace was not parseable")
        expected = Fraction(_parse_int(sm.group(1)) * q[0])
    elif str(problem.stage) == "14.12":
        f0m = re.search(rf"f\(0\)=({_NUM})", given)
        q = _ints(rf"f\(f\(f\(({_NUM})\)\)\)", goal)
        if f0m is None or q is None:
            return _unknown("fe_expansion_iteration", "stage 14.12 iteration trace was not parseable")
        expected = Fraction(q[0] + 3 * _parse_int(f0m.group(1)))
    elif str(problem.stage) == "14.13":
        am = re.search(rf"f\(2\)=({_NUM})", given)
        q = _ints(rf"f\(({_NUM})\)", goal)
        if am is None or q is None:
            return _unknown("fe_expansion_domain", "stage 14.13 domain-FE trace was not parseable")
        query = q[0]
        if query > 0 and (query & (query - 1)) == 0:
            expected = Fraction((query.bit_length() - 1) * _parse_int(am.group(1)))
        else:
            expected = "undefined"
    elif str(problem.stage) == "14.14":
        f0m = re.search(rf"f\(0\)=({_NUM})", given)
        n = _ints(r"f\((\d+)\)", goal)
        if f0m is None or n is None:
            return _unknown("fe_expansion_forcing", "stage 14.14 forcing-chain trace was not parseable")
        expected = Fraction(_parse_int(f0m.group(1)) + n[0])
    elif str(problem.stage) == "14.15":
        start = _ints(r"f\(f\((\d+)\)\)", goal)
        if start is None:
            return _unknown("fe_expansion_parity", "stage 14.15 parity-branch trace was not parseable")

        def _collatz(v: int) -> int:
            return v // 2 if v % 2 == 0 else 3 * v + 1

        expected = Fraction(_collatz(_collatz(start[0])))
    elif str(problem.stage) == "14.16":
        route = _norm13(_line(lines, "route:") or "").replace("route:", "").strip()
        if route == "iterate_base":
            cm = re.search(rf"f\(1\)=({_NUM})", given)
            n = _ints(r"f\((\d+)\)", goal)
            if cm is None or n is None:
                return _unknown("fe_expansion_recognition", "stage 14.16 iterate_base target was not parseable")
            expected = f"iterate_base: {n[0] * _parse_int(cm.group(1))}"
        elif route == "table_lookup":
            table = {int(a): int(v) for a, v in re.findall(r"f\(([0-2])\)=([0-2])", given)}
            x = _ints(r"f\(([0-2])\)", goal)
            if len(table) != 3 or x is None:
                return _unknown("fe_expansion_recognition", "stage 14.16 table_lookup target was not parseable")
            expected = f"table_lookup: {table[x[0]]}"
        else:
            return _unknown("fe_expansion_recognition", "stage 14.16 route was not recognized")
    else:
        return None

    return _answer_result(
        id=f"fe_{str(problem.stage).replace('.', '_')}_{problem_type}",
        problem=problem,
        expected=expected,
        level=CertificationLevel.C2_PROOF_LEAF,
        evidence=evidence,
    )


_ALGEBRA_INEQUALITY_GAP_ID = "algebra_inequality_gap"
_THEOREM_PRECONDITION_REJECTION_ID = "theorem_precondition_rejection"
_FE_CANDIDATE_REJECTION_ID = "fe_candidate_rejection"
_ALGEBRA_FINITE_TABLE_ID = "algebra_finite_table"
_ALGEBRA_AFFINE_VALUE_ID = "algebra_affine_value"
_ALGEBRA_BRANCH_COVERAGE_ID = "algebra_branch_coverage"
_ALGEBRA_EXACT_ANSWER_ID = "algebra_exact_leaf_answer"
_ALGEBRA_STAGE12_LEAF_ID = "algebra_stage12_exact_leaf"


def _check_exact_algebra_leaf(problem: Problem, lines: tuple[str, ...], _trace_report) -> OracleCertification | None:
    for checker in (
        _check_amgm_identity_assembly,
        _check_affine_pair_assembly,
        _check_stage12_strategy_leaf,
        _check_inequality_gap_leaf,
        _check_theorem_precondition_rejection_leaf,
        _check_fe_candidate_rejection_leaf,
        _check_finite_table_leaf,
        _check_affine_leaf,
        _check_branch_coverage_leaf,
    ):
        result = checker(problem, lines)
        if result is not None:
            return result
    return None


_ALGEBRA_PRODUCT_DOUBLE_ID = "algebra_product_double"
_ALGEBRA_AFFINE_VALUE_SECOND_ID = "algebra_affine_value_second"


def _check_amgm_identity_assembly(problem: Problem, lines: tuple[str, ...]) -> OracleCertification | None:
    """Honest 2-leaf assembly for the AM-GM identity a^2+b^2 = (a-b)^2 + 2ab.

    Two GENUINELY-DIFFERENT independently-recomputed load-bearing leaves:
      L_gap  = (a-b)^2  (squared difference)  -> algebra_inequality_gap
      L_prod = 2ab      (double product)      -> algebra_product_double
    The assembled answer is reconstructed as gap + prod and compared to
    problem.answer, so BOTH leaves are load-bearing on the answer: tampering
    either leaf's recomputed value refutes. Fires only when both prove_leaf
    lines are present (the single-leaf 30.2 style and the mixed 30.8/30.12
    inequality_gap leaf, which have no product_double, fall through)."""

    gap_leaf = _line(lines, "prove_leaf:", "inequality_gap")
    prod_leaf = _line(lines, "prove_leaf:", "product_double")
    if gap_leaf is None or prod_leaf is None:
        return None
    parsed = _parse_ab_domain(lines)
    if parsed is None:
        return _unknown(_ALGEBRA_INEQUALITY_GAP_ID, "amgm identity assembly lacks a parseable a,b domain ledger")
    a, b, domain = parsed
    if not _domain_accepts_ab(a, b, domain):
        return _refuted(_ALGEBRA_INEQUALITY_GAP_ID, "amgm identity assembly violates its declared domain")

    gap_match = re.search(r"value=\(a-b\)\^2=([+-]?\d[\d,]*).*equality=([A-Za-z_!=]+)", gap_leaf)
    prod_match = re.search(r"value=2ab=([+-]?\d[\d,]*)", prod_leaf)
    if gap_match is None or prod_match is None:
        return _unknown(_ALGEBRA_PRODUCT_DOUBLE_ID, "amgm identity assembly leaves were not parseable")

    claimed_gap = _parse_int(gap_match.group(1))
    equality_token = gap_match.group(2)
    claimed_prod = _parse_int(prod_match.group(1))
    expected_gap = (a - b) * (a - b)
    expected_prod = 2 * a * b
    expected_sum = a * a + b * b
    equality_ok = (equality_token in {"a=b", "true", "attained"} and a == b) or (
        equality_token in {"a!=b", "false", "not_equal"} and a != b
    )

    if claimed_gap != expected_gap:
        return _refuted(_ALGEBRA_INEQUALITY_GAP_ID, f"inequality_gap value {claimed_gap:,} != (a-b)^2={expected_gap:,}", details=(gap_leaf,))
    if not equality_ok:
        return _refuted(_ALGEBRA_INEQUALITY_GAP_ID, "inequality_gap equality ledger disagrees with a,b", details=(gap_leaf,))
    if claimed_prod != expected_prod:
        return _refuted(_ALGEBRA_PRODUCT_DOUBLE_ID, f"product_double value {claimed_prod:,} != 2ab={expected_prod:,}", details=(prod_leaf,))
    # Reconstruct the answer FROM the two independently-recomputed leaves.
    reconstructed = expected_gap + expected_prod
    if reconstructed != expected_sum:  # identity guard; unreachable for integers
        return _refuted(_ALGEBRA_PRODUCT_DOUBLE_ID, "assembly identity (a-b)^2+2ab != a^2+b^2")
    parsed_answer = _parse_fraction(problem.answer)
    if parsed_answer is None or parsed_answer != Fraction(reconstructed):
        return _refuted(
            _ALGEBRA_PRODUCT_DOUBLE_ID,
            f"answer {problem.answer!r} != reconstructed (a-b)^2+2ab={reconstructed:,}",
            details=(gap_leaf, prod_leaf),
        )

    gap_check = verified_check(
        id=_ALGEBRA_INEQUALITY_GAP_ID,
        backend=_BACKEND,
        kind="exact_algebra_oracle",
        message=f"exact inequality_gap leaf recomputed (a-b)^2={expected_gap:,}",
        details=(gap_leaf, f"a={a:,}; b={b:,}; domain={domain}"),
    )
    prod_check = verified_check(
        id=_ALGEBRA_PRODUCT_DOUBLE_ID,
        backend=_BACKEND,
        kind="exact_algebra_oracle",
        message=f"exact product_double leaf recomputed 2ab={expected_prod:,}; answer=a^2+b^2={expected_sum:,}",
        details=(prod_leaf, f"a={a:,}; b={b:,}; 2*{a:,}*{b:,}={expected_prod:,}"),
    )
    return OracleCertification(
        checks=(gap_check, prod_check),
        achieved_level=CertificationLevel.C2_PROOF_LEAF,
    )


def _check_affine_pair_assembly(problem: Problem, lines: tuple[str, ...]) -> OracleCertification | None:
    """Honest 2-leaf assembly for f(p)+f(q) with f affine.

    Two independently-recomputed load-bearing leaves:
      L_p = f(p) = s*p+i   -> algebra_affine_value
      L_q = f(q) = s*q+i   -> algebra_affine_value_second
    The assembled answer is reconstructed as f(p)+f(q) from the two recomputed
    leaf values and compared to problem.answer, so both are load-bearing.
    Fires only when both affine_value prove_leaf lines are present."""

    affine_leaves = [
        line for line in lines if line.startswith("prove_leaf:") and "affine_value" in line
    ]
    if len(affine_leaves) < 2:
        return None
    first, second = affine_leaves[0], affine_leaves[1]
    pattern = r"f\(x\)=(.*?)\s+target=([+-]?\d[\d,]*)\s+value=([+-]?\d[\d,]*(?:/[+-]?\d[\d,]*)?)"
    m1 = re.search(pattern, first)
    m2 = re.search(pattern, second)
    if m1 is None or m2 is None:
        return _unknown(_ALGEBRA_AFFINE_VALUE_ID, "affine pair assembly leaves were not parseable")
    recompute1 = _eval_linear(m1.group(1), _parse_int(m1.group(2)))
    recompute2 = _eval_linear(m2.group(1), _parse_int(m2.group(2)))
    claim1 = _parse_fraction(m1.group(3))
    claim2 = _parse_fraction(m2.group(3))
    if None in (recompute1, recompute2, claim1, claim2):
        return _unknown(_ALGEBRA_AFFINE_VALUE_ID, "affine pair expressions or values were not parseable")
    if claim1 != recompute1:
        return _refuted(_ALGEBRA_AFFINE_VALUE_ID, f"affine value {_fmt_fraction(claim1)} != recomputed {_fmt_fraction(recompute1)}", details=(first,))
    if claim2 != recompute2:
        return _refuted(_ALGEBRA_AFFINE_VALUE_SECOND_ID, f"affine value {_fmt_fraction(claim2)} != recomputed {_fmt_fraction(recompute2)}", details=(second,))
    reconstructed = recompute1 + recompute2
    parsed_answer = _parse_fraction(problem.answer)
    if parsed_answer is None or parsed_answer != reconstructed:
        return _refuted(
            _ALGEBRA_AFFINE_VALUE_ID,
            f"answer {problem.answer!r} != reconstructed f(p)+f(q)={_fmt_fraction(reconstructed)}",
            details=(first, second),
        )
    first_check = verified_check(
        id=_ALGEBRA_AFFINE_VALUE_ID,
        backend=_BACKEND,
        kind="exact_algebra_oracle",
        message=f"exact affine_value leaf recomputed f({m1.group(2)})={_fmt_fraction(recompute1)}",
        details=(first,),
    )
    second_check = verified_check(
        id=_ALGEBRA_AFFINE_VALUE_SECOND_ID,
        backend=_BACKEND,
        kind="exact_algebra_oracle",
        message=f"exact second affine_value leaf recomputed f({m2.group(2)})={_fmt_fraction(recompute2)}; answer=f(p)+f(q)={_fmt_fraction(reconstructed)}",
        details=(second,),
    )
    return OracleCertification(
        checks=(first_check, second_check),
        achieved_level=CertificationLevel.C2_PROOF_LEAF,
    )


def _check_stage12_strategy_leaf(problem: Problem, lines: tuple[str, ...]) -> OracleCertification | None:
    if not str(problem.stage).startswith("12."):
        return None
    for checker in (
        _check_factorization_leaf,
        _check_substitution_leaf,
        _check_vieta_leaf,
        _check_symmetric_leaf,
        _check_parameter_branch_leaf,
        _check_conjugate_leaf,
        _check_polynomial_factorization_leaf,
        _check_reciprocal_leaf,
        _check_root_taxonomy_leaf,
        _check_invariant_transition_leaf,
    ):
        result = checker(problem, lines)
        if result is not None:
            return result
    return None


def _check_factorization_leaf(problem: Problem, lines: tuple[str, ...]) -> OracleCertification | None:
    leaf = _line(lines, "prove_leaf:", "factorization_identity")
    if leaf is None:
        return None
    roots = _parse_leaf_int_list(leaf, "root_multiset")
    expr = _given_equation_expr(lines)
    if roots is None or expr is None:
        return _unknown(_ALGEBRA_STAGE12_LEAF_ID, "factorization_identity leaf or equation was not parseable")
    parsed = _parse_polynomial(expr)
    expected_coeffs = _coeffs_from_roots(roots)
    if parsed != expected_coeffs:
        return _refuted(
            _ALGEBRA_STAGE12_LEAF_ID,
            "factorization_identity roots do not expand to the given polynomial",
            details=(f"parsed={parsed}", f"expected={expected_coeffs}", leaf),
        )
    expected_answer = _fmt_int_set(roots)
    answer_error = _stage12_answer_error(problem, lines, expected_answer)
    if answer_error is not None:
        return answer_error
    return _verified(
        _ALGEBRA_STAGE12_LEAF_ID,
        f"factorization_identity recomputed roots {expected_answer}",
        level=CertificationLevel.C2_PROOF_LEAF,
        details=(expr, leaf),
    )


def _check_substitution_leaf(problem: Problem, lines: tuple[str, ...]) -> OracleCertification | None:
    leaf = _line(lines, "prove_leaf:", "substitution_identity")
    if leaf is None:
        return None
    match = re.search(r"kind=([A-Za-z_]+)", leaf)
    roots = _parse_leaf_int_list(leaf, "u_roots")
    rewrite = _line(lines, "rewrite:")
    if match is None or roots is None or rewrite is None:
        return _unknown(_ALGEBRA_STAGE12_LEAF_ID, "substitution_identity leaf or rewrite was not parseable")
    rewrite_match = re.search(r"rewrite:\s*(.*?)=0$", rewrite)
    if rewrite_match is None:
        return _unknown(_ALGEBRA_STAGE12_LEAF_ID, "substitution_identity rewrite equation was not parseable")
    parsed = _parse_polynomial(rewrite_match.group(1).replace("u", "x"))
    expected_coeffs = _coeffs_from_roots(roots)
    if parsed != expected_coeffs:
        return _refuted(
            _ALGEBRA_STAGE12_LEAF_ID,
            "substitution_identity u-roots do not expand to the rewritten polynomial",
            details=(f"parsed={parsed}", f"expected={expected_coeffs}", leaf),
        )
    kind = match.group(1)
    if kind == "shift":
        shift_match = re.search(r"shift=([+-]?\d+)", leaf)
        if shift_match is None:
            return _unknown(_ALGEBRA_STAGE12_LEAF_ID, "shift substitution leaf lacks shift value")
        shift = _parse_int(shift_match.group(1))
        expected_answer = _fmt_int_set(tuple(root - shift for root in roots))
    elif kind == "biquadratic":
        expected_answer = _fmt_biquadratic_solution(roots)
    else:
        return _unknown(_ALGEBRA_STAGE12_LEAF_ID, f"unsupported substitution_identity kind {kind!r}")
    answer_error = _stage12_answer_error(problem, lines, expected_answer)
    if answer_error is not None:
        return answer_error
    return _verified(
        _ALGEBRA_STAGE12_LEAF_ID,
        f"substitution_identity recomputed solution set {expected_answer}",
        level=CertificationLevel.C2_PROOF_LEAF,
        details=(rewrite, leaf),
    )


def _check_vieta_leaf(problem: Problem, lines: tuple[str, ...]) -> OracleCertification | None:
    leaf = _line(lines, "prove_leaf:", "vieta_identity")
    if leaf is None:
        return None
    kind = _leaf_word(leaf, "kind")
    claimed = _leaf_int(leaf, "value")
    if kind is None or claimed is None:
        return _unknown(_ALGEBRA_STAGE12_LEAF_ID, "vieta_identity leaf was not parseable")
    if kind == "coefficient_comparison":
        roots = _parse_leaf_int_list(leaf, "roots")
        if roots is None or len(roots) != 2:
            return _unknown(_ALGEBRA_STAGE12_LEAF_ID, "coefficient_comparison roots were not parseable")
        r, s = roots
        expected = -(r + s) - r * s
    else:
        root_sum = _leaf_int(leaf, "sum")
        product = _leaf_int(leaf, "product")
        if root_sum is None or product is None:
            return _unknown(_ALGEBRA_STAGE12_LEAF_ID, "vieta_identity sum/product were not parseable")
        if kind == "shifted_product":
            shift = _leaf_int(leaf, "shift")
            if shift is None:
                return _unknown(_ALGEBRA_STAGE12_LEAF_ID, "shifted_product leaf lacks shift")
            expected = product + shift * root_sum + shift * shift
        elif kind == "sum_of_squares":
            expected = root_sum * root_sum - 2 * product
        else:
            return _unknown(_ALGEBRA_STAGE12_LEAF_ID, f"unsupported vieta_identity kind {kind!r}")
    return _stage12_numeric_leaf_result(problem, lines, leaf, claimed, expected, "vieta_identity")


def _check_symmetric_leaf(problem: Problem, lines: tuple[str, ...]) -> OracleCertification | None:
    leaf = _line(lines, "prove_leaf:", "symmetric_identity")
    if leaf is None:
        return None
    kind = _leaf_word(leaf, "kind")
    root_sum = _leaf_int(leaf, "sum")
    product = _leaf_int(leaf, "product")
    claimed = _leaf_int(leaf, "value")
    if kind is None or root_sum is None or product is None or claimed is None:
        return _unknown(_ALGEBRA_STAGE12_LEAF_ID, "symmetric_identity leaf was not parseable")
    if kind == "cubic_sum":
        expected = root_sum**3 - 3 * product * root_sum
    elif kind == "difference_square":
        expected = root_sum * root_sum - 4 * product
    else:
        return _unknown(_ALGEBRA_STAGE12_LEAF_ID, f"unsupported symmetric_identity kind {kind!r}")
    return _stage12_numeric_leaf_result(problem, lines, leaf, claimed, expected, "symmetric_identity")


def _check_parameter_branch_leaf(problem: Problem, lines: tuple[str, ...]) -> OracleCertification | None:
    leaf = _line(lines, "prove_leaf:", "parameter_branch")
    if leaf is None:
        return None
    boundary = _leaf_int(leaf, "boundary")
    claimed_rhs = _leaf_int(leaf, "rhs_at_boundary")
    given = _line(lines, "given:")
    if boundary is None or claimed_rhs is None or given is None:
        return _unknown(_ALGEBRA_STAGE12_LEAF_ID, "parameter_branch leaf or given line was not parseable")
    match = re.search(r"given:\s+\((.*?)\)x=(.*)$", given)
    if match is None:
        return _unknown(_ALGEBRA_STAGE12_LEAF_ID, "parameter_branch equation was not parseable")
    divisor_boundary = _parse_m_linear_zero(match.group(1))
    rhs_at_boundary = _eval_m_square_shift(match.group(2), boundary)
    if divisor_boundary != boundary or rhs_at_boundary is None:
        return _unknown(_ALGEBRA_STAGE12_LEAF_ID, "parameter_branch divisor or rhs was not parseable")
    if rhs_at_boundary != claimed_rhs:
        return _refuted(
            _ALGEBRA_STAGE12_LEAF_ID,
            f"parameter_branch rhs_at_boundary {claimed_rhs:,} does not equal recomputed {rhs_at_boundary:,}",
            details=(given, leaf),
        )
    branch_text = "all real x" if claimed_rhs == 0 else "no solution"
    if branch_text not in problem.answer:
        return _refuted(_ALGEBRA_STAGE12_LEAF_ID, "parameter_branch boundary result disagrees with problem answer", details=(problem.answer, leaf))
    answer_error = _stage12_answer_error(problem, lines, problem.answer)
    if answer_error is not None:
        return answer_error
    return _verified(
        _ALGEBRA_STAGE12_LEAF_ID,
        f"parameter_branch recomputed boundary m={boundary:,} as {branch_text}",
        level=CertificationLevel.C2_PROOF_LEAF,
        details=(given, leaf),
    )


def _check_conjugate_leaf(problem: Problem, lines: tuple[str, ...]) -> OracleCertification | None:
    leaf = _line(lines, "prove_leaf:", "conjugate_rationalization")
    if leaf is None:
        return None
    numerator = _leaf_int(leaf, "numerator")
    radicands = _parse_leaf_int_list(leaf, "radicands")
    denominator = _leaf_int(leaf, "denominator")
    if numerator is None or radicands is None or len(radicands) != 2 or denominator is None:
        return _unknown(_ALGEBRA_STAGE12_LEAF_ID, "conjugate_rationalization leaf was not parseable")
    a, b = radicands
    if a <= 0 or b <= 0:
        return _refuted(_ALGEBRA_STAGE12_LEAF_ID, "conjugate_rationalization radicands must be positive")
    expected_denominator = a - b
    if expected_denominator == 0:
        return _refuted(_ALGEBRA_STAGE12_LEAF_ID, "conjugate_rationalization denominator is zero")
    if denominator != expected_denominator:
        return _refuted(
            _ALGEBRA_STAGE12_LEAF_ID,
            f"conjugate_rationalization denominator {denominator:,} does not equal {expected_denominator:,}",
            details=(leaf,),
        )
    expected_answer = _fmt_conjugate_answer(numerator, a, b, denominator)
    answer_error = _stage12_answer_error(problem, lines, expected_answer)
    if answer_error is not None:
        return answer_error
    return _verified(
        _ALGEBRA_STAGE12_LEAF_ID,
        f"conjugate_rationalization recomputed denominator {denominator:,}",
        level=CertificationLevel.C2_PROOF_LEAF,
        details=(leaf,),
    )


def _check_polynomial_factorization_leaf(problem: Problem, lines: tuple[str, ...]) -> OracleCertification | None:
    leaf = _line(lines, "prove_leaf:", "polynomial_factorization")
    if leaf is None:
        return None
    roots = _parse_leaf_int_list(leaf, "root_multiset")
    given = _line(lines, "given:")
    if roots is None or given is None:
        return _unknown(_ALGEBRA_STAGE12_LEAF_ID, "polynomial_factorization leaf or given line was not parseable")
    match = re.search(r"P\(x\)=(.*)$", given)
    if match is None:
        return _unknown(_ALGEBRA_STAGE12_LEAF_ID, "polynomial_factorization polynomial was not parseable")
    parsed = _parse_polynomial(match.group(1))
    expected_coeffs = _coeffs_from_roots(roots)
    if parsed != expected_coeffs:
        return _refuted(
            _ALGEBRA_STAGE12_LEAF_ID,
            "polynomial_factorization roots do not expand to the given polynomial",
            details=(f"parsed={parsed}", f"expected={expected_coeffs}", leaf),
        )
    if problem.problem_type == "root_multiplicity_taxonomy":
        expected_answer = _fmt_multiplicity_answer(roots)
    else:
        expected_answer = _fmt_int_set(roots)
    answer_error = _stage12_answer_error(problem, lines, expected_answer)
    if answer_error is not None:
        return answer_error
    return _verified(
        _ALGEBRA_STAGE12_LEAF_ID,
        f"polynomial_factorization recomputed roots {expected_answer}",
        level=CertificationLevel.C2_PROOF_LEAF,
        details=(match.group(1), leaf),
    )


def _check_reciprocal_leaf(problem: Problem, lines: tuple[str, ...]) -> OracleCertification | None:
    leaf = _line(lines, "prove_leaf:", "reciprocal_identity")
    if leaf is None:
        return None
    kind = _leaf_word(leaf, "kind")
    root_sum = _leaf_int(leaf, "sum")
    claimed = _leaf_int(leaf, "value")
    given = _line(lines, "given:")
    if kind is None or root_sum is None or claimed is None or given is None:
        return _unknown(_ALGEBRA_STAGE12_LEAF_ID, "reciprocal_identity leaf was not parseable")
    if "x != 0" not in given:
        return _refuted(_ALGEBRA_STAGE12_LEAF_ID, "reciprocal_identity lacks x != 0 domain condition")
    if kind == "reciprocal_square":
        expected = root_sum * root_sum - 2
    elif kind == "reciprocal_cube":
        expected = root_sum**3 - 3 * root_sum
    else:
        return _unknown(_ALGEBRA_STAGE12_LEAF_ID, f"unsupported reciprocal_identity kind {kind!r}")
    return _stage12_numeric_leaf_result(problem, lines, leaf, claimed, expected, "reciprocal_identity")


def _check_root_taxonomy_leaf(problem: Problem, lines: tuple[str, ...]) -> OracleCertification | None:
    leaf = _line(lines, "prove_leaf:", "root_taxonomy")
    if leaf is None:
        return None
    a = _leaf_int(leaf, "a")
    b = _leaf_int(leaf, "b")
    c = _leaf_int(leaf, "c")
    claimed_discriminant = _leaf_int(leaf, "discriminant")
    taxonomy = _leaf_word(leaf, "taxonomy")
    if None in {a, b, c, claimed_discriminant} or taxonomy is None:
        return _unknown(_ALGEBRA_STAGE12_LEAF_ID, "root_taxonomy leaf was not parseable")
    assert a is not None and b is not None and c is not None and claimed_discriminant is not None
    discriminant = b * b - 4 * a * c
    expected_taxonomy = "linear" if a == 0 else "repeated" if discriminant == 0 else "two_real" if discriminant > 0 else "no_real"
    if claimed_discriminant != discriminant or taxonomy != expected_taxonomy:
        return _refuted(
            _ALGEBRA_STAGE12_LEAF_ID,
            "root_taxonomy discriminant or taxonomy disagrees with recomputation",
            details=(f"discriminant={discriminant:,}", f"taxonomy={expected_taxonomy}", leaf),
        )
    answer_error = _stage12_answer_error(problem, lines, expected_taxonomy)
    if answer_error is not None:
        return answer_error
    return _verified(
        _ALGEBRA_STAGE12_LEAF_ID,
        f"root_taxonomy recomputed discriminant {discriminant:,} and case {expected_taxonomy}",
        level=CertificationLevel.C2_PROOF_LEAF,
        details=(leaf,),
    )


def _check_invariant_transition_leaf(problem: Problem, lines: tuple[str, ...]) -> OracleCertification | None:
    leaf = _line(lines, "prove_leaf:", "invariant_transition")
    if leaf is None:
        return None
    modulus = _leaf_int(leaf, "modulus")
    start = _leaf_int(leaf, "start")
    finish = _leaf_int(leaf, "finish")
    residue_start = _leaf_int(leaf, "residue_start")
    residue_finish = _leaf_int(leaf, "residue_finish")
    if None in {modulus, start, finish, residue_start, residue_finish}:
        return _unknown(_ALGEBRA_STAGE12_LEAF_ID, "invariant_transition leaf was not parseable")
    assert modulus is not None and start is not None and finish is not None
    assert residue_start is not None and residue_finish is not None
    if modulus <= 0:
        return _refuted(_ALGEBRA_STAGE12_LEAF_ID, "invariant_transition modulus is nonpositive")
    recomputed_start = start % modulus
    recomputed_finish = finish % modulus
    if (residue_start, residue_finish) != (recomputed_start, recomputed_finish):
        return _refuted(
            _ALGEBRA_STAGE12_LEAF_ID,
            "invariant_transition residues disagree with recomputation",
            details=(leaf,),
        )
    expected_answer = "same parity" if recomputed_start == recomputed_finish else "opposite parity"
    answer_error = _stage12_answer_error(problem, lines, expected_answer)
    if answer_error is not None:
        return answer_error
    return _verified(
        _ALGEBRA_STAGE12_LEAF_ID,
        f"invariant_transition recomputed residues modulo {modulus:,}",
        level=CertificationLevel.C2_PROOF_LEAF,
        details=(leaf,),
    )


def _check_inequality_gap_leaf(problem: Problem, lines: tuple[str, ...]) -> OracleCertification | None:
    leaf = _line(lines, "prove_leaf:", "inequality_gap")
    equality_audit = False
    if leaf is None:
        leaf = _line(lines, "prove_leaf:", "equality_gap_audit")
        equality_audit = leaf is not None
    if leaf is None:
        return None
    parsed = _parse_ab_domain(lines)
    if parsed is None:
        return _unknown(_ALGEBRA_INEQUALITY_GAP_ID, "inequality_gap leaf did not expose parseable a,b domain data")
    a, b, domain = parsed
    if not _domain_accepts_ab(a, b, domain):
        return _refuted(_ALGEBRA_INEQUALITY_GAP_ID, "inequality_gap leaf violates its declared domain")

    match = re.search(r"(?:gap|value)=\(a-b\)\^2=([+-]?\d[\d,]*).*equality=([A-Za-z_!=]+)", leaf)
    if match is None and equality_audit:
        match = re.search(r"value=([+-]?\d[\d,]*).*witness=([A-Za-z_!=]+)", leaf)
    if match is None:
        return _unknown(_ALGEBRA_INEQUALITY_GAP_ID, "inequality_gap leaf was not parseable")
    claimed_gap = _parse_int(match.group(1))
    equality_token = match.group(2)
    expected_gap = (a - b) * (a - b)
    equality_ok = (
        equality_token in {"a=b", "true", "attained"} and a == b
    ) or (
        # `rejected` is the equality_gap_audit witness when a != b (22.x equality lane, which
        # draws a != b on half its draws since 2026-11-07); `attained` is its a = b twin.
        equality_token in {"a!=b", "false", "not_equal", "rejected"} and a != b
    )
    if claimed_gap != expected_gap:
        return _refuted(
            _ALGEBRA_INEQUALITY_GAP_ID,
            f"inequality_gap value {claimed_gap:,} does not equal (a-b)^2={expected_gap:,}",
            details=(leaf,),
        )
    if not equality_ok:
        return _refuted(
            _ALGEBRA_INEQUALITY_GAP_ID,
            "inequality_gap equality ledger disagrees with a,b",
            details=(leaf,),
        )
    answer_error = _exact_leaf_answer_error(problem, lines)
    if answer_error is not None:
        return answer_error
    if equality_audit:
        primary = verified_check(
            id=_ALGEBRA_INEQUALITY_GAP_ID,
            backend=_BACKEND,
            kind="exact_algebra_oracle",
            message=f"exact equality_gap_audit leaf recomputed (a-b)^2={expected_gap:,}",
            details=(f"a={a:,}; b={b:,}; domain={domain}", leaf),
        )
        alias = verified_check(
            id="equality_attainment_audit",
            backend=_BACKEND,
            kind="exact_algebra_oracle",
            message="equality attainment audit recomputed",
            details=(leaf,),
        )
        return OracleCertification(
            checks=(primary, alias),
            achieved_level=CertificationLevel.C2_PROOF_LEAF,
        )
    return _verified(
        _ALGEBRA_INEQUALITY_GAP_ID,
        f"exact inequality_gap leaf recomputed (a-b)^2={expected_gap:,}",
        level=CertificationLevel.C2_PROOF_LEAF,
        details=(f"a={a:,}; b={b:,}; domain={domain}", leaf),
    )


def _check_theorem_precondition_rejection_leaf(problem: Problem, lines: tuple[str, ...]) -> OracleCertification | None:
    if _line(lines, "verified_by:", _THEOREM_PRECONDITION_REJECTION_ID) is None:
        return None
    reject = _line(lines, "reject:")
    precondition_check = _line(lines, "gate:")
    parsed = _parse_ab_domain(lines)
    if reject is None or precondition_check is None or parsed is None:
        return _unknown(
            _THEOREM_PRECONDITION_REJECTION_ID,
            "theorem_precondition_rejection leaf lacks reject, gate, or a,b domain ledger",
        )
    if "missing" not in reject or "precondition" not in reject:
        return _refuted(
            _THEOREM_PRECONDITION_REJECTION_ID,
            "theorem_precondition_rejection did not state a missing theorem precondition",
            details=(reject,),
        )
    a, b, domain = parsed
    if not _domain_accepts_ab(a, b, domain):
        return _refuted(
            _THEOREM_PRECONDITION_REJECTION_ID,
            "theorem_precondition_rejection leaf violates its declared domain",
            details=(f"a={a:,}; b={b:,}; domain={domain}",),
        )
    match = re.search(r"gap=([+-]?\d[\d,]*)", precondition_check)
    if match is None:
        return _unknown(
            _THEOREM_PRECONDITION_REJECTION_ID,
            "theorem_precondition_rejection gate lacks a recomputed square gap",
            details=(precondition_check,),
        )
    claimed_gap = _parse_int(match.group(1))
    expected_gap = (a - b) * (a - b)
    if claimed_gap != expected_gap:
        return _refuted(
            _THEOREM_PRECONDITION_REJECTION_ID,
            f"theorem_precondition_rejection gap {claimed_gap:,} does not equal (a-b)^2={expected_gap:,}",
            details=(precondition_check,),
        )
    leaf_binding = _leaf_binding_detail(lines, _THEOREM_PRECONDITION_REJECTION_ID)
    primary = verified_check(
        id=_ALGEBRA_INEQUALITY_GAP_ID,
        backend=_BACKEND,
        kind="exact_algebra_oracle",
        message=f"rejected theorem shortcut replaced by checked square gap {expected_gap:,}",
        details=tuple(
            detail
            for detail in (
                leaf_binding,
                f"a={a:,}; b={b:,}; domain={domain}",
                reject,
                precondition_check,
            )
            if detail is not None
        ),
    )
    alias = verified_check(
        id=_THEOREM_PRECONDITION_REJECTION_ID,
        backend=_BACKEND,
        kind="exact_algebra_oracle",
        message="theorem precondition rejection is bound to the checked inequality gap leaf",
        details=tuple(detail for detail in (leaf_binding, reject, precondition_check) if detail is not None),
    )
    return OracleCertification(
        checks=(primary, alias),
        achieved_level=CertificationLevel.C2_PROOF_LEAF,
    )


def _check_fe_candidate_rejection_leaf(problem: Problem, lines: tuple[str, ...]) -> OracleCertification | None:
    if _line(lines, "verified_by:", _FE_CANDIDATE_REJECTION_ID) is None:
        return None
    reject = _line(lines, "reject:")
    precondition_check = _line(lines, "gate:")
    parsed = _parse_ab_domain(lines)
    if reject is None or precondition_check is None or parsed is None:
        return _unknown(
            _FE_CANDIDATE_REJECTION_ID,
            "fe_candidate_rejection leaf lacks reject, gate, or a,b domain ledger",
        )
    if "violates" not in reject:
        return _refuted(
            _FE_CANDIDATE_REJECTION_ID,
            "fe_candidate_rejection did not state the rejected candidate violation",
            details=(reject,),
        )
    a, b, domain = parsed
    if not _domain_accepts_ab(a, b, domain):
        return _refuted(
            _FE_CANDIDATE_REJECTION_ID,
            "fe_candidate_rejection leaf violates its declared domain",
            details=(f"a={a:,}; b={b:,}; domain={domain}",),
        )
    match = re.search(r"f\(([+-]?\d[\d,]*)\)=([+-]?\d[\d,]*)", precondition_check)
    if match is None:
        return _unknown(
            _FE_CANDIDATE_REJECTION_ID,
            "fe_candidate_rejection gate lacks a parseable affine value",
            details=(precondition_check,),
        )
    target = _parse_int(match.group(1))
    claimed = _parse_int(match.group(2))
    slope = a or 1
    expected = slope * target + b
    if target != a + b:
        return _refuted(
            _FE_CANDIDATE_REJECTION_ID,
            f"fe_candidate_rejection target {target:,} does not equal a+b={a + b:,}",
            details=(precondition_check,),
        )
    if claimed != expected:
        return _refuted(
            _FE_CANDIDATE_REJECTION_ID,
            f"fe_candidate_rejection value {claimed:,} does not equal f({target:,})={expected:,}",
            details=(precondition_check,),
        )
    leaf_binding = _leaf_binding_detail(lines, _FE_CANDIDATE_REJECTION_ID)
    primary = verified_check(
        id=_ALGEBRA_AFFINE_VALUE_ID,
        backend=_BACKEND,
        kind="exact_algebra_oracle",
        message=f"rejected FE candidate checked by affine value f({target:,})={expected:,}",
        details=tuple(
            detail
            for detail in (
                leaf_binding,
                f"a={a:,}; b={b:,}; domain={domain}; slope={slope:,}; target={target:,}",
                reject,
                precondition_check,
            )
            if detail is not None
        ),
    )
    alias = verified_check(
        id=_FE_CANDIDATE_REJECTION_ID,
        backend=_BACKEND,
        kind="exact_algebra_oracle",
        message="FE candidate rejection is bound to the checked affine-value leaf",
        details=tuple(detail for detail in (leaf_binding, reject, precondition_check) if detail is not None),
    )
    return OracleCertification(
        checks=(primary, alias),
        achieved_level=CertificationLevel.C2_PROOF_LEAF,
    )


def _check_finite_table_leaf(problem: Problem, lines: tuple[str, ...]) -> OracleCertification | None:
    leaf = _line(lines, "prove_leaf:", "finite_table")
    if leaf is None:
        leaf = _line(lines, "prove_leaf:", "orbit_closed")
    if leaf is None:
        return None
    entries = _table_entries(lines)
    if not entries:
        return _unknown(_ALGEBRA_FINITE_TABLE_ID, "finite_table leaf did not expose a parseable f table")
    table: dict[int, int] = {}
    for arg, value in entries:
        previous = table.get(arg)
        if previous is not None and previous != value:
            return _refuted(_ALGEBRA_FINITE_TABLE_ID, "finite_table leaf assigns two values to the same input")
        table[arg] = value

    match = re.search(r"target=f\^([+-]?\d[\d,]*)\(([+-]?\d[\d,]*)\)\s+value=([+-]?\d[\d,]*)", leaf)
    if match is None:
        match = re.search(r"steps=([+-]?\d[\d,]*)\s+value=([+-]?\d[\d,]*)", leaf)
        start_match = re.search(r"start=([+-]?\d[\d,]*)", leaf)
        if match is not None and start_match is not None:
            match = _FiniteTableMatch(match.group(1), start_match.group(1), match.group(2))
    if match is None:
        return _unknown(_ALGEBRA_FINITE_TABLE_ID, "finite_table target was not parseable")
    iterations = _parse_int(match.group(1))
    value = _parse_int(match.group(2))
    claimed = _parse_int(match.group(3))
    if iterations < 0:
        return _refuted(_ALGEBRA_FINITE_TABLE_ID, "finite_table iteration count is negative")
    for _ in range(iterations):
        if value not in table:
            return _refuted(_ALGEBRA_FINITE_TABLE_ID, "finite_table iteration leaves the table domain")
        value = table[value]
    if value != claimed:
        return _refuted(
            _ALGEBRA_FINITE_TABLE_ID,
            f"finite_table value {claimed:,} does not equal recomputed {value:,}",
            details=(leaf,),
        )
    answer_error = _exact_leaf_answer_error(problem, lines)
    if answer_error is not None:
        return answer_error
    return _verified(
        _ALGEBRA_FINITE_TABLE_ID,
        f"exact finite_table leaf recomputed value {value:,}",
        level=CertificationLevel.C2_PROOF_LEAF,
        details=(f"table={dict(sorted(table.items()))}", leaf),
    )


def _check_affine_leaf(problem: Problem, lines: tuple[str, ...]) -> OracleCertification | None:
    leaf = _line(lines, "prove_leaf:", "affine_value")
    if leaf is None:
        return None
    match = re.search(r"f\(x\)=(.*?)\s+target=([+-]?\d[\d,]*)\s+value=([+-]?\d[\d,]*(?:/[+-]?\d[\d,]*)?)", leaf)
    if match is None:
        return _unknown(_ALGEBRA_AFFINE_VALUE_ID, "affine_value leaf was not parseable")
    target = _parse_int(match.group(2))
    claimed = _parse_fraction(match.group(3))
    recomputed = _eval_linear(match.group(1), target)
    if claimed is None or recomputed is None:
        return _unknown(_ALGEBRA_AFFINE_VALUE_ID, "affine expression or value was not parseable")
    if claimed != recomputed:
        return _refuted(
            _ALGEBRA_AFFINE_VALUE_ID,
            f"affine value {_fmt_fraction(claimed)} does not equal recomputed {_fmt_fraction(recomputed)}",
            details=(leaf,),
        )
    answer_error = _exact_leaf_answer_error(problem, lines)
    if answer_error is not None:
        return answer_error
    return _verified(
        _ALGEBRA_AFFINE_VALUE_ID,
        f"exact affine_value leaf recomputed f({target:,})={_fmt_fraction(recomputed)}",
        level=CertificationLevel.C2_PROOF_LEAF,
        details=(leaf,),
    )


def _check_branch_coverage_leaf(problem: Problem, lines: tuple[str, ...]) -> OracleCertification | None:
    leaf = _line(lines, "prove_leaf:", "branch_coverage")
    branch = _line(lines, "branch_exhaustive:")
    if leaf is None and branch is None:
        return None
    if leaf is None or branch is None:
        return _unknown(_ALGEBRA_BRANCH_COVERAGE_ID, "branch coverage needs both prove_leaf and branch_exhaustive lines")
    parsed_leaf = _parse_branch_line(leaf)
    parsed_branch = _parse_branch_line(branch)
    if parsed_leaf is None or parsed_branch is None:
        return _unknown(_ALGEBRA_BRANCH_COVERAGE_ID, "branch coverage was not parseable")
    if parsed_leaf != parsed_branch:
        return _refuted(_ALGEBRA_BRANCH_COVERAGE_ID, "branch coverage leaf disagrees with branch_exhaustive ledger")
    modulus, residues = parsed_branch
    if modulus <= 0:
        return _refuted(_ALGEBRA_BRANCH_COVERAGE_ID, "branch modulus is nonpositive")
    covered = {residue % modulus for residue in residues}
    if covered != set(range(modulus)):
        return _refuted(_ALGEBRA_BRANCH_COVERAGE_ID, "branch residues do not cover every class")
    answer_error = _exact_leaf_answer_error(problem, lines)
    if answer_error is not None:
        return answer_error
    return _verified(
        _ALGEBRA_BRANCH_COVERAGE_ID,
        f"exact branch coverage verified modulo {modulus:,}",
        level=CertificationLevel.C2_PROOF_LEAF,
        details=(branch, leaf),
    )


def _parse_ab_domain(lines: tuple[str, ...]) -> tuple[int, int, str] | None:
    for line in lines:
        if not line.startswith(("given:", "domain:", "gate:")):
            continue
        match = re.search(r"\ba=([+-]?\d[\d,]*).*?\bb=([+-]?\d[\d,]*).*?\bdomain=([A-Za-z_]+)", line)
        if match is not None:
            return _parse_int(match.group(1)), _parse_int(match.group(2)), match.group(3)
    return None


def _leaf_binding_detail(lines: tuple[str, ...], check_id: str) -> str | None:
    for line in lines:
        match = re.fullmatch(
            rf"verified_by:\s+([A-Z][A-Za-z0-9_]*)\s*<-\s*{re.escape(check_id)}\s*",
            line,
        )
        if match is not None:
            return f"certifies_leaf={match.group(1)}"
    return None


def _domain_accepts_ab(a: int, b: int, domain: str) -> bool:
    if domain == "positive":
        return a > 0 and b > 0
    if domain == "nonnegative":
        return a >= 0 and b >= 0
    if domain == "positive_or_checked":
        return a > 0 and b > 0
    return False


def _table_entries(lines: tuple[str, ...]) -> tuple[tuple[int, int], ...]:
    entries: list[tuple[int, int]] = []
    for line in lines:
        for arg, value in re.findall(r"\bf\(([+-]?\d[\d,]*)\)=([+-]?\d[\d,]*)", line):
            entries.append((_parse_int(arg), _parse_int(value)))
    return tuple(entries)


def _parse_branch_line(line: str) -> tuple[int, tuple[int, ...]] | None:
    match = re.search(r"modulus=([+-]?\d[\d,]*).*residues=\{([^}]*)\}", line)
    if match is None:
        return None
    residues = tuple(_parse_int(part.strip()) for part in match.group(2).split(",") if part.strip())
    return _parse_int(match.group(1)), residues


def _parse_leaf_int_list(line: str, key: str) -> tuple[int, ...] | None:
    match = re.search(rf"\b{re.escape(key)}=\[([^\]]*)\]", line)
    if match is None:
        return None
    raw = match.group(1).strip()
    if raw == "":
        return ()
    values: list[int] = []
    for part in raw.split(";"):
        part = part.strip()
        if not re.fullmatch(r"[+-]?\d+", part):
            return None
        values.append(_parse_int(part))
    return tuple(values)


def _leaf_int(line: str, key: str) -> int | None:
    match = re.search(rf"\b{re.escape(key)}=([+-]?\d[\d,]*)\b", line)
    if match is None:
        return None
    return _parse_int(match.group(1))


def _leaf_word(line: str, key: str) -> str | None:
    match = re.search(rf"\b{re.escape(key)}=([A-Za-z_][A-Za-z0-9_]*)\b", line)
    return match.group(1) if match is not None else None


def _given_equation_expr(lines: tuple[str, ...]) -> str | None:
    given = _line(lines, "given:")
    if given is None:
        return None
    match = re.search(r"given:\s+equation=(.*)=0$", given)
    return match.group(1) if match is not None else None


def _fmt_int_set(values: tuple[int, ...] | list[int]) -> str:
    return "{" + ", ".join(_fmt_int(value) for value in sorted(set(values))) + "}"


def _fmt_biquadratic_solution(u_roots: tuple[int, ...]) -> str:
    integer_values: set[int] = set()
    radical_values: list[str] = []
    for u_value in sorted(set(u_roots)):
        if u_value < 0:
            continue
        if u_value == 0:
            integer_values.add(0)
            continue
        root = int(u_value**0.5)
        while (root + 1) * (root + 1) <= u_value:
            root += 1
        while root * root > u_value:
            root -= 1
        if root * root == u_value:
            integer_values.update({-root, root})
        else:
            radical = f"sqrt({_fmt_int(u_value)})"
            radical_values.extend((f"-{radical}", radical))
    if radical_values:
        parts = [_fmt_int(value) for value in sorted(integer_values)]
        parts.extend(radical_values)
        return "{" + ", ".join(parts) + "}"
    return _fmt_int_set(tuple(integer_values))


def _fmt_conjugate_answer(numerator: int, a: int, b: int, denominator: int) -> str:
    coeff = "" if numerator == 1 else _fmt_int(numerator)
    return f"{coeff}(sqrt({_fmt_int(a)}) - sqrt({_fmt_int(b)}))/{_fmt_int(denominator)}"


def _fmt_multiplicity_answer(roots: tuple[int, ...]) -> str:
    counts: dict[int, int] = {}
    for root in roots:
        counts[root] = counts.get(root, 0) + 1
    ordered = sorted(counts.items(), key=lambda item: (-item[1], item[0]))
    return "; ".join(f"{_fmt_int(root)} multiplicity {multiplicity}" for root, multiplicity in ordered)


def _parse_m_linear_zero(expr: str) -> int | None:
    compact = expr.replace(" ", "")
    if compact == "m":
        return 0
    match = re.fullmatch(r"m([+-])(\d[\d,]*)", compact)
    if match is None:
        return None
    value = _parse_int(match.group(2))
    return value if match.group(1) == "-" else -value


def _eval_m_square_shift(expr: str, m_value: int) -> int | None:
    compact = expr.replace(" ", "")
    if compact == "m^2":
        shift = 0
    else:
        match = re.fullmatch(r"m\^2([+-])(\d[\d,]*)", compact)
        if match is None:
            return None
        raw = _parse_int(match.group(2))
        shift = raw if match.group(1) == "+" else -raw
    return m_value * m_value + shift


def _stage12_numeric_leaf_result(
    problem: Problem,
    lines: tuple[str, ...],
    leaf: str,
    claimed: int,
    expected: int,
    label: str,
) -> OracleCertification:
    if claimed != expected:
        return _refuted(
            _ALGEBRA_STAGE12_LEAF_ID,
            f"{label} value {claimed:,} does not equal recomputed {expected:,}",
            details=(leaf,),
        )
    answer_error = _stage12_answer_error(problem, lines, _fmt_int(expected))
    if answer_error is not None:
        return answer_error
    return _verified(
        _ALGEBRA_STAGE12_LEAF_ID,
        f"{label} recomputed value {expected:,}",
        level=CertificationLevel.C2_PROOF_LEAF,
        details=(leaf,),
    )


def _stage12_answer_error(problem: Problem, lines: tuple[str, ...], expected: str) -> OracleCertification | None:
    answer_line = _line(lines, "answer:")
    if answer_line is None:
        return _unknown(_ALGEBRA_STAGE12_LEAF_ID, "exact Stage 12 proof leaf lacks an answer line")
    recorded = answer_line.removeprefix("answer:").strip()
    accepted_recorded = {expected, f"x in {expected}"}
    if recorded not in accepted_recorded:
        return _refuted(
            _ALGEBRA_STAGE12_LEAF_ID,
            f"answer line {recorded!r} does not match recomputed {expected!r}",
        )
    if problem.answer.strip() != expected:
        return _refuted(
            _ALGEBRA_STAGE12_LEAF_ID,
            f"problem answer {problem.answer!r} does not match recomputed {expected!r}",
        )
    return None


def _exact_leaf_answer_error(problem: Problem, lines: tuple[str, ...]) -> OracleCertification | None:
    answer_line = _line(lines, "answer:")
    if answer_line is None:
        return _unknown(_ALGEBRA_EXACT_ANSWER_ID, "exact algebra leaf lacks an answer line")
    recorded = answer_line.removeprefix("answer:").strip()
    if recorded != problem.answer.strip():
        return _refuted(
            _ALGEBRA_EXACT_ANSWER_ID,
            f"answer line {recorded!r} does not match problem answer {problem.answer!r}",
        )
    return None


def _parse_tables(given: str) -> dict[str, dict[int, int]]:
    tables: dict[str, dict[int, int]] = {}
    for name, arg, value in re.findall(r"\b([fg])\(([+-]?\d[\d,]*)\)=([+-]?\d[\d,]*)", given):
        tables.setdefault(name, {})[_parse_int(arg)] = _parse_int(value)
    return tables


_Checker = Callable[[Problem, tuple[str, ...], StrategyTraceValidationReport], OracleCertification | None]

_CHECKERS: tuple[_Checker, ...] = (
    _check_exact_algebra_leaf,
    _check_stage12_expansion,
    _check_stage13_strategy,
    _check_stage14_strategy,
)
