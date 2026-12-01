"""Exact Boolean logic certification oracle for Stage 34."""

from __future__ import annotations

import base64
import json

from olympiad_data.certification.levels import CertificationLevel
from olympiad_data.certification.oracles import OracleCertification, refuted_check, verified_check
from olympiad_data.core.boolean_expr import (
    assignments, bool_text, classify, complexity, equivalent, eval_expr, truth_vector,
)
from olympiad_data.core.types import Domain
from olympiad_data.generators.base import Problem
from olympiad_data.traces.strategy import StrategyTraceValidationReport


def _certify_bool_assembly(problem: Problem, data: dict) -> OracleCertification:
    """Honest 2-leaf assembly: recompute the classification AND the true-row
    count independently, emit one verified check per leaf."""
    from olympiad_data.core.boolean_expr import variables, truth_vector
    expr = str(data["expr"])
    names = tuple(sorted(set(variables(expr))))
    tv = truth_vector(expr, names)
    trues = sum(1 for b in tv if b)
    cls = "tautology" if trues == len(tv) else ("contradiction" if trues == 0 else "satisfiable")
    expected = f"class={cls},true_rows={trues}"
    if problem.answer != expected:
        return OracleCertification(checks=(refuted_check(
            id="bool_assembly", backend="python_exact", kind="boolean_logic_exact",
            message=f"answer {problem.answer!r} != recomputed {expected!r}"),))
    return OracleCertification(
        checks=(
            verified_check(id="bool_true_rows", backend="python_exact", kind="boolean_logic_exact",
                           message="assembly leaf: true-row count recomputed", details=("certifies_leaf=L_t", f"true_rows={trues}")),
            verified_check(id="bool_classification", backend="python_exact", kind="boolean_logic_exact",
                           message="assembly leaf: classification recomputed", details=("certifies_leaf=L_c", f"class={cls}")),
        ),
        achieved_level=CertificationLevel.C2_PROOF_LEAF,
    )


def certify(problem: Problem, trace_report: StrategyTraceValidationReport) -> OracleCertification:
    if problem.domain is not Domain.COMBINATORICS or not trace_report.valid:
        return OracleCertification()
    payload = _extract_payload(problem)
    if payload is None:
        return OracleCertification()
    if payload.get("family") == "bool_assembly":
        return _certify_bool_assembly(problem, payload)
    try:
        leaf_answer = _expected_answer(payload)
        expected_leaf = str(payload.get("expected_leaf_answer", payload.get("answer", "")))
        expected_problem_answer = str(payload["answer"])
    except Exception as exc:
        return OracleCertification(
            checks=(
                refuted_check(
                    id="boolean_logic_exact",
                    backend="python_exact",
                    kind="boolean_logic_exact",
                    message=f"invalid Boolean payload: {exc}",
                ),
            )
        )
    if leaf_answer != expected_leaf:
        return OracleCertification(
            checks=(
                refuted_check(
                    id="boolean_logic_exact",
                    backend="python_exact",
                    kind="boolean_logic_exact",
                    message=f"payload_answer={expected_leaf!r} independently_recomputed={leaf_answer!r}",
                ),
            )
        )
    if problem.answer != expected_problem_answer:
        return OracleCertification(
            checks=(
                refuted_check(
                    id="boolean_logic_exact",
                    backend="python_exact",
                    kind="boolean_logic_exact",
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
                id="boolean_logic_exact",
                backend="python_exact",
                kind="boolean_logic_exact",
                message="exact Boolean payload independently recomputed",
                details=details,
            ),
        ),
        achieved_level=CertificationLevel.C2_PROOF_LEAF,
    )


# Families this oracle owns. Stage 34 shares Domain.COMBINATORICS with the
# probability (31) and discrete-structures (35) oracles, all of which now read
# ``cert_payload``; each must ignore payloads whose family it does not own so a
# sibling oracle does not refute another stage's problem.
_OWN_FAMILIES = frozenset({
    "truth_eval", "equivalence", "implication_variant", "classification", "simplification",
    "quantifier", "quantifier_negation", "exists_witness", "sat", "bool_assembly",
})


def _extract_payload(problem: Problem) -> dict[str, object] | None:
    cert_payload = getattr(problem, "cert_payload", None)
    if cert_payload:
        data = _loads_payload(cert_payload.strip())
        return data if data.get("family") in _OWN_FAMILIES else None
    for step in problem.steps:
        line = step.content.strip()
        if "boolean_logic" not in line:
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
    if family == "truth_eval":
        # The vector is recomputed from `expr` + the declared `vars` order
        # ONLY -- never from the generator's answer string -- so a generator
        # that mis-evaluated a row fails certification instead of certifying
        # its own mistake. `truth_vector`'s row order (product over
        # (False, True), first name slowest) matches the generator's `_rows`
        # (product over (0, 1)) exactly: both are standard binary counting on
        # the same variable tuple.
        names = tuple(str(v) for v in data["vars"])
        bits = truth_vector(str(data["expr"]), names)
        return "".join("1" if b else "0" for b in bits)
    if family == "equivalence":
        return "equivalent" if equivalent(str(data["expr"]), str(data["target"])) else "not_equivalent"
    if family == "implication_variant":
        # verdict+witness (34.3): "equivalent"/"not_equivalent" alone is one
        # bit. The witness -- the true-row count when equivalent, or the
        # mismatch count plus the first falsifying assignment when not -- is
        # recomputed HERE from `expr`/`target`/`vars` only, never from the
        # generator's answer string, so a corrupted witness is refuted just
        # like a corrupted verdict (not ungraded decoration). `vars` fixes
        # the enumeration order to match the generator's `_rows` exactly
        # (same contract as the `truth_eval` branch above).
        names = tuple(str(v) for v in data["vars"])
        expr, target = str(data["expr"]), str(data["target"])
        tv_e = truth_vector(expr, names)
        tv_t = truth_vector(target, names)
        if tv_e == tv_t:
            trues = sum(1 for b in tv_e if b)
            return f"equivalent,trues={trues}"
        asns = assignments(names)
        mismatch_idxs = [i for i in range(len(tv_e)) if tv_e[i] != tv_t[i]]
        wit_asn = asns[mismatch_idxs[0]]
        wit = ",".join(f"{n}={1 if wit_asn[n] else 0}" for n in names)
        return f"not_equivalent,mismatches={len(mismatch_idxs)},wit={wit}"
    if family == "classification":
        return classify(str(data["expr"]))
    if family == "simplification":
        expr, target = str(data["expr"]), str(data["target"])
        if not equivalent(expr, target):
            return "invalid:not_equivalent"
        if complexity(target) > complexity(expr):
            return "invalid:not_smaller"
        return "valid_simplification"
    if family == "exists_witness":
        domain = list(data["domain"])
        values = [bool(v) for v in data["truth_values"]]
        _require_matching_finite_predicate(data, values)
        idx = next((i for i, v in enumerate(values) if not v), None)
        return "none" if idx is None else f"x={domain[idx]}"
    if family == "quantifier":
        values = [bool(value) for value in data["truth_values"]]
        _require_matching_finite_predicate(data, values)
        if data["quantifier"] == "forall":
            # Verdict plus certificate (34.8): the count of elements actually
            # checked when the claim holds, and the LEAST counterexample when
            # it does not. Recomputed here from the raw predicate table.
            domain = list(data["domain"])
            if all(values):
                return f"true,checked={len(domain)}"
            return f"false,x={domain[values.index(False)]}"
        if data["quantifier"] == "exists":
            return bool_text(any(values))
        raise ValueError(f"unsupported quantifier {data['quantifier']!r}")
    if family == "quantifier_negation":
        values = [bool(value) for value in data["truth_values"]]
        _require_matching_finite_predicate(data, values)
        return "equivalent" if (not all(values)) == any(not value for value in values) else "not_equivalent"
    if family == "sat":
        return "unsat" if classify(str(data["expr"])) == "contradiction" else "sat"
    raise ValueError(f"unsupported family {family!r}")


def _require_matching_finite_predicate(data: dict[str, object], values: list[bool]) -> None:
    domain = list(data["domain"])
    if len(domain) != len(values):
        raise ValueError("finite predicate ledger must align domain entries with truth values")
