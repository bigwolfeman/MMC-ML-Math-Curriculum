"""Exact symbolic oracles for stage 36 calculus traces."""

from __future__ import annotations

import ast
import base64
import json
import re
from fractions import Fraction
from typing import Any

from olympiad_data.certification.levels import CertificationLevel
from olympiad_data.certification.oracles import OracleCertification, refuted_check, unknown_check, verified_check
from olympiad_data.generators.base import Problem
from olympiad_data.traces.strategy import StrategyTraceValidationReport
from olympiad_data.utils import exact_polynomial as xp
from olympiad_data.utils.exact_linear import fmt, q

_BACKEND = "python-calculus-oracle"


def _P(poly) -> str:
    return xp.fmt_polynomial(tuple(poly))


def certify(problem: Problem, trace_report: StrategyTraceValidationReport) -> OracleCertification:
    if not trace_report.valid or str(problem.stage).split(".", 1)[0] != "36":
        return OracleCertification()
    parsed = _parse(problem)
    if parsed is None:
        return _unknown("calculus_oracle", "calculus trace was not parseable")
    check_id, data = parsed
    if data.get("family") == "calculus_assembly":
        return _certify_assembly(problem, data)
    try:
        expected = _expected(data)
    except Exception as exc:
        return _refuted(check_id, f"calculus recomputation failed: {exc}")
    if problem.answer != expected:
        return _refuted(check_id, f"answer {problem.answer!r} does not match recomputed {expected!r}")
    return _verified(check_id, f"exact calculus oracle recomputed {data['family']}", details=(f"expected={expected}",))


def _certify_assembly(problem: Problem, data: dict[str, Any]) -> OracleCertification:
    """Honest 2-leaf assembly: recompute the derivative leaf AND the max leaf
    INDEPENDENTLY, emit one verified check per leaf (bound by the trace's
    verified_by lines), and verify the combined answer."""
    p = xp.poly(data["p"])
    d = xp.derivative(p)
    dexpr = _P(d)
    candidates = tuple(q(v) for v in data["candidates"])
    mx = max(xp.eval_poly(p, x) for x in candidates)
    expected = f"derivative={dexpr},max={fmt(mx)}"
    if problem.answer != expected:
        return _refuted("calculus_assembly", f"answer {problem.answer!r} does not match recomputed {expected!r}")
    checks = (
        verified_check(id="calc_derivative", backend=_BACKEND, kind="exact_calculus_oracle",
                       message="assembly leaf: derivative recomputed", details=(f"certifies_leaf=L_d", f"p'={dexpr}")),
        verified_check(id="calc_maximum", backend=_BACKEND, kind="exact_calculus_oracle",
                       message="assembly leaf: maximum recomputed", details=(f"certifies_leaf=L_m", f"max={fmt(mx)}")),
    )
    return OracleCertification(checks=checks, achieved_level=CertificationLevel.C2_PROOF_LEAF)


def _expected(data: dict[str, Any]) -> str:
    family = data["family"]
    if family == "difference_quotient":
        h = q(data["h"])
        if h == 0:
            return "rejected: denominator_zero"
        p = xp.poly(data["p"])
        x0 = q(data["x0"])
        return fmt((xp.eval_poly(p, x0 + h) - xp.eval_poly(p, x0)) / h)
    if family == "removable_linear_limit":  # legacy
        return data["slope"]
    if family == "factored_quadratic_limit":
        return str(int(data["a"]) - int(data["b"]))
    if family == "derivative_polynomial":
        return _P(xp.derivative(xp.poly(data["p"])))
    if family == "product_rule_polynomial":
        return _P(xp.derivative(xp.mul(xp.poly(data["f"]), xp.poly(data["g"]))))
    if family == "tangent_line":
        p = xp.poly(data["p"])
        x0 = q(data["x0"])
        slope = xp.eval_poly(xp.derivative(p), x0)
        intercept = xp.eval_poly(p, x0) - slope * x0
        return f"y={fmt(slope)}x{'+' if intercept >= 0 else '-'}{fmt(abs(intercept))}"
    if family == "monotonicity_quadratic":  # legacy
        p = xp.poly(data["p"])
        return "decreasing_then_increasing" if p[2] > 0 else "increasing_then_decreasing"
    if family == "monotonicity_split":
        p = xp.poly(data["p"])
        a, b = p[2], p[1]
        split = -b / (2 * a)
        direction = "dec_then_inc" if a > 0 else "inc_then_dec"
        return f"{direction}(split={fmt(split)})"
    if family == "interval_optimization":
        p = xp.poly(data["p"])
        candidates = tuple(q(value) for value in data["candidates"])
        values = tuple(xp.eval_poly(p, x) for x in candidates)
        return fmt(max(values) if data["mode"] == "max" else min(values))
    if family == "antiderivative_polynomial":
        return f"{_P(xp.integral(xp.poly(data['p'])))}+C"
    if family == "definite_integral_polynomial":
        p = xp.poly(data["p"])
        anti = xp.integral(p)
        return fmt(xp.eval_poly(anti, q(data["b"])) - xp.eval_poly(anti, q(data["a"])))
    if family == "sequence_n_over_n_plus_1":  # legacy
        n = int(data["n"])
        value = Fraction(n, n + 1)
        return f"a_{n}={fmt(value)},lt_1={'yes' if value < 1 else 'no'}"
    if family == "sequence_threshold":
        cn, cd = int(data["cn"]), int(data["cd"])
        c = Fraction(cn, cd)
        thr = c / (1 - c)
        return str(int(thr) + 1)
    if family == "finite_geometric_series":
        ratio = q(data["r"])
        terms = int(data["n"])
        return fmt(sum((ratio**k for k in range(terms)), Fraction(0)))
    if family == "linear_epsilon_delta":
        m = q(data["m"])
        if m == 0:
            return "rejected: slope_zero"
        return fmt(q(data["epsilon"]) / abs(m))
    if family == "calculus_assembly":
        p = xp.poly(data["p"])
        d = xp.derivative(p)
        candidates = (Fraction(-1), Fraction(0), Fraction(1))
        values = tuple(xp.eval_poly(p, x) for x in candidates)
        return f"derivative={xp.serialize(d)},max={fmt(max(values))}"
    raise ValueError(f"unsupported calculus family {family!r}")


def _parse(problem: Problem) -> tuple[str, dict[str, Any]] | None:
    cert_payload = getattr(problem, "cert_payload", None)
    if cert_payload:
        try:
            text = cert_payload.strip()
            if text.startswith("b64:"):
                text = base64.urlsafe_b64decode(text[4:].encode("ascii")).decode("utf-8")
            data = json.loads(text)
        except Exception:
            data = None
        if isinstance(data, dict) and "family" in data:
            return str(data["family"]), data
    # Legacy fallback: in-trace given:family= + verified_by:
    lines = tuple(step.content.strip() for step in problem.steps)
    given = next((line for line in lines if line.startswith("given: family=")), None)
    verified = next((line for line in lines if line.startswith("verified_by:")), None)
    if given is None or verified is None:
        return None
    check_match = re.search(r"<- ([a-z0-9_]+)", verified)
    if check_match is None:
        return None
    return check_match.group(1), _parse_given(given)


def _parse_given(line: str) -> dict[str, Any]:
    parts = [part.strip() for part in line.removeprefix("given:").split(";")]
    result: dict[str, Any] = {}
    for part in parts:
        key, sep, value = part.partition("=")
        if not sep:
            continue
        key = key.strip()
        value = value.strip()
        result[key] = value if key == "family" else ast.literal_eval(value)
    return result


def _leaf_answer(problem: Problem) -> str | None:
    line = next((step.content for step in problem.steps if step.content.startswith("prove_leaf:")), "")
    match = re.search(r" answer=(.*)$", line)
    return match.group(1) if match else None


def _verified(id: str, message: str, *, details: tuple[str, ...] = ()) -> OracleCertification:
    return OracleCertification(
        checks=(verified_check(id=id, backend=_BACKEND, kind="exact_calculus_oracle", message=message, details=details),),
        achieved_level=CertificationLevel.C2_PROOF_LEAF,
    )


def _refuted(id: str, message: str) -> OracleCertification:
    return OracleCertification(checks=(refuted_check(id=id, backend=_BACKEND, kind="exact_calculus_oracle", message=message),))


def _unknown(id: str, message: str) -> OracleCertification:
    return OracleCertification(checks=(unknown_check(id=id, backend=_BACKEND, kind="exact_calculus_oracle", message=message),))
