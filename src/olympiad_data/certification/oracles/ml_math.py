"""Finite ML-math oracles for stage 37.

Rewritten for the 2026-07-19 trace grammar: EXACT recomputation only (the float
softmax/entropy/CE/KL paths are gone — replaced by dyadic/log₂ forms), data read
from ``Problem.cert_payload``, answer compared against ``problem.answer``. Answer
strings use the same clean formatters as the generator, so a verified answer is
byte-identical by construction and a fabricated one refutes. 37.12 is a genuine
2-leaf assembly (normalize + cross-entropy), each leaf independently recomputed.
"""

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
from olympiad_data.generators.trace_notation import num as _num
from olympiad_data.traces.strategy import StrategyTraceValidationReport
from olympiad_data.utils import exact_linear as xl

_BACKEND = "python-ml-math-oracle"


def _fr(x) -> str:
    """Answer formatting, shared with the generator via `trace_notation.num`.

    `certify` compares `problem.answer != expected` as raw strings, so this must
    stay byte-identical to the generator's formatter. Both now route through the
    one canonical minus glyph; importing the shared helper rather than
    re-implementing it is what stops the two from drifting apart again.
    """
    return _num(x)


def _tup(fracs) -> str:
    return "(" + ",".join(_fr(v) for v in fracs) + ")"


def _exp2(p: Fraction) -> int:
    return p.denominator.bit_length() - 1


def certify(problem: Problem, trace_report: StrategyTraceValidationReport) -> OracleCertification:
    if not trace_report.valid or str(problem.stage).split(".", 1)[0] != "37":
        return OracleCertification()
    parsed = _parse(problem)
    if parsed is None:
        return _unknown("ml_math_oracle", "ML-math payload was not parseable")
    check_id, data = parsed
    if data.get("family") == "ml_assembly":
        return _certify_ml_assembly(problem, data)
    try:
        expected = _expected(data)
    except Exception as exc:
        return _refuted(check_id, f"ML-math recomputation failed: {exc}")
    if problem.answer != expected:
        return _refuted(check_id, f"answer {problem.answer!r} does not match recomputed {expected!r}")
    return _verified(check_id, f"ML-math oracle recomputed {data['family']}", details=(f"expected={expected}",))


def _certify_ml_assembly(problem: Problem, data: dict) -> OracleCertification:
    """Honest 2-leaf assembly: recompute the normalized distribution p AND the
    label cross-entropy independently; emit one verified check per leaf."""
    w = [int(v) for v in data["w"]]
    s = sum(w)
    p = [Fraction(wi, s) for wi in w]
    label = int(data["label"])
    e = _exp2(p[label])
    expected = f"p={_tup(p)},ce={e}"
    if problem.answer != expected:
        return OracleCertification(checks=(refuted_check(
            id="ml_assembly", backend=_BACKEND, kind="exact_ml_math_oracle",
            message=f"answer {problem.answer!r} != recomputed {expected!r}"),))
    return OracleCertification(
        checks=(
            verified_check(id="ml_normalize", backend=_BACKEND, kind="exact_ml_math_oracle",
                           message="assembly leaf: normalization recomputed", details=("certifies_leaf=L_p", f"p={_tup(p)}")),
            verified_check(id="ml_cross_entropy", backend=_BACKEND, kind="exact_ml_math_oracle",
                           message="assembly leaf: cross-entropy recomputed", details=("certifies_leaf=L_ce", f"ce={e}")),
        ),
        achieved_level=CertificationLevel.C2_PROOF_LEAF,
    )


def _expected(data: dict[str, Any]) -> str:
    family = data["family"]
    if family == "normalize_weights":
        w = [int(v) for v in data["w"]]
        s = sum(w)
        return _tup(Fraction(wi, s) for wi in w)
    if family == "ce_pow2":
        p = [Fraction(v) for v in data["p"]]
        pl = p[int(data["label"])]
        if pl <= 0:
            return "rejected:zero_label_probability"
        return str(_exp2(pl))
    if family == "entropy_dyadic":
        p = [Fraction(v) for v in data["p"]]
        return _fr(sum(pi * _exp2(pi) for pi in p if pi > 0))
    if family == "kl_pow2":
        p = [Fraction(v) for v in data["p"]]
        q = [Fraction(v) for v in data["q"]]
        if any(pi > 0 and qi == 0 for pi, qi in zip(p, q)):
            return "rejected:undefined_kl"
        return _fr(sum(p[i] * (_exp2(q[i]) - _exp2(p[i])) for i in range(len(p)) if p[i] > 0))
    if family == "covariance_matrix":
        rows = [[Fraction(v) for v in r] for r in data["data"]]
        m = len(rows)
        cols = list(zip(*rows))
        means = [sum(c) / m for c in cols]
        centered = [[v - means[j] for j, v in enumerate(row)] for row in rows]
        cov = [[sum(r[i] * r[j] for r in centered) / m for j in range(2)] for i in range(2)]
        return xl.lit_matrix(cov)
    if family == "standardization":
        values = [Fraction(v) for v in data["values"]]
        mean = sum(values) / len(values)
        if all(v == values[0] for v in values):
            return "rejected:sigma_zero"
        return xl.lit_vector([v - mean for v in values])
    if family == "linear_regression_1d":
        xs = [Fraction(v) for v in data["x"]]
        ys = [Fraction(v) for v in data["y"]]
        n = len(xs)
        xb = sum(xs) / n
        yb = sum(ys) / n
        denom = sum((x - xb) ** 2 for x in xs)
        if denom == 0:
            return "rejected:denominator_zero"
        slope = sum((x - xb) * (y - yb) for x, y in zip(xs, ys)) / denom
        intercept = yb - slope * xb
        return f"slope={_fr(slope)},intercept={_fr(intercept)}"
    if family == "least_squares_matrix":
        col = [Fraction(r[0]) for r in data["A"]]
        b = [Fraction(v) for v in data["b"]]
        ata = sum(c * c for c in col)
        atb = sum(col[i] * b[i] for i in range(len(col)))
        return _fr(atb / ata)
    if family == "chain_gradient":
        w, x, y = Fraction(data["w"]), Fraction(data["x"]), Fraction(data["y"])
        return _fr(2 * (w * x - y) * x)
    if family == "l2_regularization":
        w = [Fraction(v) for v in data["weights"]]
        lam = Fraction(data["lambda_"])
        penalty = lam * sum(v * v for v in w)
        grad = [2 * lam * v for v in w]
        return f"penalty={_fr(penalty)},grad={xl.lit_vector(grad)}"
    if family == "confusion_metrics":
        tp, fp, tn, fn = (int(data[k]) for k in ("tp", "fp", "tn", "fn"))
        if tp + fp == 0 or tp + fn == 0 or (2 * tp + fp + fn) == 0:
            return "rejected:metric_denominator_zero"
        acc = Fraction(tp + tn, tp + fp + tn + fn)
        prec = Fraction(tp, tp + fp)
        rec = Fraction(tp, tp + fn)
        f1 = Fraction(2 * tp, 2 * tp + fp + fn)
        return f"accuracy={_fr(acc)},precision={_fr(prec)},recall={_fr(rec)},f1={_fr(f1)}"
    raise ValueError(f"unsupported ML-math family {family!r}")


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
    # Legacy fallback.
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


def _verified(id: str, message: str, *, details: tuple[str, ...] = ()) -> OracleCertification:
    return OracleCertification(
        checks=(verified_check(id=id, backend=_BACKEND, kind="exact_ml_math_oracle", message=message, details=details),),
        achieved_level=CertificationLevel.C2_PROOF_LEAF,
    )


def _refuted(id: str, message: str) -> OracleCertification:
    return OracleCertification(checks=(refuted_check(id=id, backend=_BACKEND, kind="exact_ml_math_oracle", message=message),))


def _unknown(id: str, message: str) -> OracleCertification:
    return OracleCertification(checks=(unknown_check(id=id, backend=_BACKEND, kind="exact_ml_math_oracle", message=message),))
