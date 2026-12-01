"""Exact probability/statistics certification oracle for Stage 31."""

from __future__ import annotations

import base64
import json
from fractions import Fraction

from olympiad_data.certification.levels import CertificationLevel
from olympiad_data.certification.oracles import OracleCertification, refuted_check, verified_check
from olympiad_data.core.exact_finite import (
    conditional_probability,
    covariance,
    finite_mean,
    finite_median,
    finite_modes,
    finite_probability,
    finite_variance,
    fraction_text,
)
# INDEPENDENT recompute for the binomial (31.8) and geometric (31.9) families:
# these must NOT reuse core.exact_finite's binomial_probability /
# geometric_probability (the ones the generator computes with), or a
# bug/monkeypatch there would make the generator emit a wrong answer and this
# oracle "confirm" it. _independent_finite is a separate implementation with
# byte-identical output on valid inputs.
from olympiad_data.certification.oracles._independent_finite import (
    binomial_probability,
    geometric_probability,
)
from olympiad_data.core.types import Domain
from olympiad_data.generators.base import Problem
from olympiad_data.traces.strategy import StrategyTraceValidationReport


def _certify_prob_assembly(problem: Problem, data: dict) -> OracleCertification:
    """Honest 2-leaf assembly: independently recompute P(A) and P(Aᶜ), emit one
    verified check per leaf (bound by the trace's verified_by lines)."""
    space, fav = data["sample_space"], data["favorable"]
    n, k = len(set(space)), len(set(fav) & set(space))
    pa = fraction_text(Fraction(k, n))
    pac = fraction_text(Fraction(n - k, n))
    expected = f"P(A)={pa},P(Ac)={pac}"
    if problem.answer != expected:
        return OracleCertification(checks=(refuted_check(
            id="prob_assembly", backend="python_exact", kind="probability_stats_exact",
            message=f"answer {problem.answer!r} != recomputed {expected!r}"),))
    return OracleCertification(
        checks=(
            verified_check(id="prob_event", backend="python_exact", kind="probability_stats_exact",
                           message="assembly leaf: P(A) recomputed", details=("certifies_leaf=L_pa", f"P(A)={pa}")),
            verified_check(id="prob_complement", backend="python_exact", kind="probability_stats_exact",
                           message="assembly leaf: P(Aᶜ) recomputed", details=("certifies_leaf=L_pac", f"P(Ac)={pac}")),
        ),
        achieved_level=CertificationLevel.C2_PROOF_LEAF,
    )


def certify(problem: Problem, trace_report: StrategyTraceValidationReport) -> OracleCertification:
    if problem.domain is not Domain.COMBINATORICS or not trace_report.valid:
        return OracleCertification()
    payload = _extract_payload(problem)
    if payload is None:
        return OracleCertification()
    if payload.get("family") == "prob_assembly":
        return _certify_prob_assembly(problem, payload)
    try:
        leaf_answer = _expected_answer(payload)
        expected_leaf = str(payload.get("expected_leaf_answer", payload.get("answer", "")))
        expected_problem_answer = str(payload["answer"])
    except Exception as exc:
        return OracleCertification(
            checks=(
                refuted_check(
                    id="probability_stats_exact",
                    backend="python_exact",
                    kind="probability_stats_exact",
                    message=f"invalid probability/statistics payload: {exc}",
                ),
            )
        )
    if leaf_answer != expected_leaf:
        return OracleCertification(
            checks=(
                refuted_check(
                    id="probability_stats_exact",
                    backend="python_exact",
                    kind="probability_stats_exact",
                    message=f"payload_answer={expected_leaf!r} independently_recomputed={leaf_answer!r}",
                ),
            )
        )
    if problem.answer != expected_problem_answer:
        return OracleCertification(
            checks=(
                refuted_check(
                    id="probability_stats_exact",
                    backend="python_exact",
                    kind="probability_stats_exact",
                    message=f"problem_answer={problem.answer!r} payload_answer={expected_problem_answer!r}",
                ),
            )
        )
    details = (f"family={payload['family']}", f"leaf_answer={leaf_answer}")
    leaf = payload.get("leaf")
    if isinstance(leaf, str):
        details = (f"certifies_leaf={leaf}",) + details
    return OracleCertification(
        checks=(
            verified_check(
                id="probability_stats_exact",
                backend="python_exact",
                kind="probability_stats_exact",
                message="exact probability/statistics payload independently recomputed",
                details=details,
            ),
        ),
        achieved_level=CertificationLevel.C2_PROOF_LEAF,
    )


# Families this oracle owns. Stage 31 shares Domain.COMBINATORICS with the
# boolean-logic (34) and discrete-structures (35) oracles, which also read
# ``cert_payload``; ignore payloads whose family this oracle does not own so a
# sibling stage's payload is not misread and refuted here.
_OWN_FAMILIES = frozenset({
    "finite_probability", "union_probability", "conditional_probability",
    "bayes_update", "independence", "expectation", "variance", "binomial",
    "geometric", "descriptive_stats", "z_score", "confidence_interval",
    "hypothesis_decision", "covariance", "prob_assembly",
})


def _extract_payload(problem: Problem) -> dict[str, object] | None:
    # Prefer the out-of-band certification payload (the b64 blob no longer
    # travels in the supervised trace); fall back to any legacy in-trace
    # ``... data=b64:`` line for backward compatibility.
    cert_payload = getattr(problem, "cert_payload", None)
    if cert_payload:
        data = _loads_payload(cert_payload.strip())
        return data if data.get("family") in _OWN_FAMILIES else None
    for step in problem.steps:
        line = step.content.strip()
        if "probability_stats" not in line:
            continue
        marker = "data="
        if marker not in line:
            continue
        return _loads_payload(line.split(marker, 1)[1])
    return None


def _loads_payload(text: str) -> dict[str, object]:
    if text.startswith("b64:"):
        text = base64.urlsafe_b64decode(text.removeprefix("b64:").encode("ascii")).decode("utf-8")
    return json.loads(text)


def _expected_answer(data: dict[str, object]) -> str:
    family = data["family"]
    if family == "finite_probability":
        # Reject lane: an event element outside the sample space is not a valid
        # event; the correct answer is the explicit rejection, independently
        # re-derived here (so a fabricated fraction on this data would refute).
        if not set(data["favorable"]).issubset(set(data["sample_space"])):
            return "rejected:not_event"
        return fraction_text(finite_probability(data["favorable"], data["sample_space"]))
    if family == "union_probability":
        total = _nonnegative_count(data, "total")
        if total == 0:
            raise ValueError("union probability requires positive total")
        a = _bounded_count(data, "a", total)
        b = _bounded_count(data, "b", total)
        overlap = _bounded_count(data, "overlap", total)
        if overlap > min(a, b):
            raise ValueError("overlap cannot exceed either event count")
        if a + b - overlap > total:
            raise ValueError("union count cannot exceed total")
        return fraction_text(Fraction(a + b - overlap, total))
    if family == "conditional_probability":
        result = conditional_probability(data["event"], data["condition"])
        return "undefined" if result is None else fraction_text(result)
    if family == "bayes_update":
        prior = [Fraction(value) for value in data["prior_weights"]]
        likelihood = [Fraction(value) for value in data["likelihood_weights"]]
        if len(prior) != len(likelihood) or not prior:
            raise ValueError("Bayes update requires matching non-empty ledgers")
        if any(value < 0 for value in (*prior, *likelihood)):
            raise ValueError("Bayes weights must be non-negative")
        target = int(data["target"])
        if target < 0 or target >= len(prior):
            raise ValueError("Bayes target index is out of range")
        weights = [p * l for p, l in zip(prior, likelihood)]
        denominator = sum(weights)
        return "undefined" if denominator == 0 else fraction_text(weights[target] / denominator)
    if family == "independence":
        total = _nonnegative_count(data, "total")
        if total == 0:
            raise ValueError("independence requires positive total")
        a = _bounded_count(data, "a", total)
        b = _bounded_count(data, "b", total)
        intersection = _bounded_count(data, "intersection", total)
        if intersection > min(a, b):
            raise ValueError("intersection cannot exceed either event count")
        if intersection < max(0, a + b - total):
            raise ValueError("intersection is too small for the event counts")
        expected = Fraction(intersection, total) == Fraction(a, total) * Fraction(b, total)
        return "independent" if expected else "dependent"
    if family == "expectation":
        return fraction_text(finite_mean(data["values"], data["weights"]))
    if family == "variance":
        return fraction_text(finite_variance(data["values"]))
    if family == "binomial":
        return fraction_text(binomial_probability(int(data["n"]), int(data["k"]), Fraction(str(data["p"]))))
    if family == "geometric":
        return fraction_text(geometric_probability(int(data["k"]), Fraction(str(data["p"]))))
    if family == "descriptive_stats":
        values = data["values"]
        return (
            f"mean={fraction_text(finite_mean(values))};"
            f"median={fraction_text(finite_median(values))};"
            f"mode={','.join(str(v) for v in finite_modes(values))};"
            f"range={max(values) - min(values)}"
        )
    if family == "z_score":
        sigma = int(data["sigma"])
        if sigma < 0:
            raise ValueError("sigma must be non-negative")
        return "undefined" if sigma == 0 else fraction_text(Fraction(int(data["x"]) - int(data["mu"]), sigma))
    if family == "confidence_interval":
        center = int(data["center"])
        margin = int(data["margin"])
        if margin < 0:
            raise ValueError("confidence interval margin must be non-negative")
        return f"[{center - margin},{center + margin}]"
    if family == "hypothesis_decision":
        p_value = Fraction(str(data["p_value"]))
        alpha = Fraction(str(data["alpha"]))
        if not (0 <= p_value <= 1 and 0 <= alpha <= 1):
            raise ValueError("p-value and alpha must lie in [0, 1]")
        return "reject" if p_value <= alpha else "fail_to_reject"
    if family == "covariance":
        return f"covariance={fraction_text(covariance(data['xs'], data['ys']))}"
    raise ValueError(f"unsupported family {family!r}")


def _nonnegative_count(data: dict[str, object], key: str) -> int:
    value = int(data[key])
    if value < 0:
        raise ValueError(f"{key} must be non-negative")
    return value


def _bounded_count(data: dict[str, object], key: str, total: int) -> int:
    value = _nonnegative_count(data, key)
    if value > total:
        raise ValueError(f"{key} cannot exceed total")
    return value
