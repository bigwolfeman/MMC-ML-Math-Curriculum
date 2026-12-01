"""Exact mixed-strategy recognition oracle checks.

Stage 17 recognition traces are often intentionally shallow: they ask for a
first move and a rejected distractor, not a full proof.  This oracle promotes
only the narrow subset that exposes parseable precondition atoms for both the
selected move and each rejected distractor.
"""

from __future__ import annotations

import re
from dataclasses import dataclass

from olympiad_data.certification.levels import CertificationLevel
from olympiad_data.certification.oracles import (
    OracleCertification,
    refuted_check,
    unknown_check,
    verified_check,
)
from olympiad_data.certification.report import CertificationCheck
from olympiad_data.generators.base import Problem
from olympiad_data.generators.cert_payload import decode_cert_payload
from olympiad_data.generators.strategy_routes import (
    LANE_ROUTES,
    RouteError,
    recompute,
)
from olympiad_data.traces.strategy import StrategyTraceValidationReport
from olympiad_data.traces.tools import VerificationStatus


_BACKEND = "python_mixed_strategy"
_KIND = "stage17_mixed_strategy_oracle"
_ROUTE_KIND = "stage17_route_execution"
_CERT_FAMILY = "stage17_route"

_STAGE17_RECOGNITION_KEYS = frozenset(
    {
        "algebra_vs_inequality",
        "geometry_vs_algebraization",
        "counting_vs_recurrence",
        "number_theory_vs_bounding",
        "invariant_recognition",
        "substitution_recognition",
        "theorem_recognition_mixed",
        "domain_handoff",
    }
)

_STAGE17_KEY_BY_STAGE = {
    "17.1": "algebra_vs_inequality",
    "17.2": "geometry_vs_algebraization",
    "17.3": "counting_vs_recurrence",
    "17.4": "number_theory_vs_bounding",
    "17.5": "invariant_recognition",
    "17.6": "substitution_recognition",
    "17.7": "theorem_recognition_mixed",
}

_FIRST_MOVES: dict[str, frozenset[str]] = {
    "algebraic_solve": frozenset(),
    "inequality_bound": frozenset(),
    "coordinate_algebra": frozenset({"line -> circle", "place coordinates because target is metric"}),
    "synthetic_geometry": frozenset({"cyclic_opposite_angles", "construct auxiliary predicate before theorem"}),
    "recurrence": frozenset({"T(n)"}),
    "direct_count": frozenset({"include/exclude"}),
    "modular_obstruction": frozenset({"mod 4"}),
    "finite_bound": frozenset({"x<=floor(sqrt(n))"}),
    "residue_invariant": frozenset(),
    "parity_invariant": frozenset(),
    "symmetric_substitution": frozenset({"set s=x+1/x"}),
    "repeated_inner_substitution": frozenset(),
    "am_gm_direct": frozenset({"pair_terms;equality_case", "check positivity then choose AM-GM/Cauchy family"}),
    "crt_construction": frozenset({"construct x=a+m1*t", "compute gcd gate before selecting inverse/CRT/Euler"}),
    "inverse_mod": frozenset({"compute gcd gate before selecting inverse/CRT/Euler"}),
    "ptolemy": frozenset({"ptolemy_relation"}),
    "domain_handoff": frozenset({"first leaf exposes handoff interface; second leaf consumes it"}),
    "theorem_repair": frozenset({"insert missing lemma before proof assembly"}),
}


@dataclass(frozen=True, slots=True)
class _AtomState:
    values: dict[str, bool]
    conflicts: tuple[str, ...]


def certify(
    problem: Problem,
    trace_report: StrategyTraceValidationReport,
) -> OracleCertification:
    """Certify exact Stage 17 first-move/distractor recognition leaves."""

    if not trace_report.valid or not _is_stage17(problem):
        return OracleCertification()

    # New route-then-execute path (family_17 rewrite): the generator carries a
    # structured payload; the oracle independently recomputes the executed
    # answer and refuses to certify if it disagrees with the stated answer.
    payload = decode_cert_payload(getattr(problem, "cert_payload", None))
    if isinstance(payload, dict) and payload.get("family") == _CERT_FAMILY:
        return _certify_route(problem, payload)

    strategy_key = trace_report.strategy_key or _STAGE17_KEY_BY_STAGE.get(str(problem.stage))
    if strategy_key is not None and strategy_key not in _STAGE17_RECOGNITION_KEYS:
        return OracleCertification()

    lines = tuple(step.content.strip() for step in problem.steps)
    result = _certify_exact_trace(lines)
    if result:
        checks = tuple(result)
        achieved = (
            CertificationLevel.C2_PROOF_LEAF
            if all(check.status is VerificationStatus.VERIFIED for check in checks)
            else None
        )
        return OracleCertification(checks=checks, achieved_level=achieved)

    return OracleCertification(
        checks=(
            unknown_check(
                id="stage17_mixed_strategy_unparsed",
                backend=_BACKEND,
                kind=_KIND,
                message=(
                    "Stage 17 recognition trace has no exact selected-precondition "
                    "and rejected-distractor atom certificate"
                ),
            ),
        )
    )


def _is_stage17(problem: Problem) -> bool:
    return str(problem.stage).startswith("17.")


# --------------------------------------------------------------------------
# Route-then-execute certification (family_17 rewrite)
# --------------------------------------------------------------------------
def _route_verified(message: str, details: tuple[str, ...] = ()) -> OracleCertification:
    return OracleCertification(
        checks=(
            verified_check(
                id="stage17_route_execution",
                backend=_BACKEND,
                kind=_ROUTE_KIND,
                message=message,
                details=details,
            ),
        ),
        achieved_level=CertificationLevel.C2_PROOF_LEAF,
    )


def _route_refuted(message: str, details: tuple[str, ...] = ()) -> OracleCertification:
    return OracleCertification(
        checks=(
            refuted_check(
                id="stage17_route_execution",
                backend=_BACKEND,
                kind=_ROUTE_KIND,
                message=message,
                details=details,
            ),
        )
    )


def _route_unknown(message: str, details: tuple[str, ...] = ()) -> OracleCertification:
    return OracleCertification(
        checks=(
            unknown_check(
                id="stage17_route_execution",
                backend=_BACKEND,
                kind=_ROUTE_KIND,
                message=message,
                details=details,
            ),
        )
    )


def _trace_route(problem: Problem) -> str | None:
    for step in problem.steps:
        content = step.content.strip()
        if content.startswith("route:"):
            return content.removeprefix("route:").strip()
    return None


def _has_distractor_gate(problem: Problem, distractor: str) -> bool:
    for step in problem.steps:
        content = step.content.strip()
        if content.startswith("gate:") and "✗" in content and distractor in content:
            return True
    return False


def _certify_route(problem: Problem, payload: dict) -> OracleCertification:
    stage = str(problem.stage)
    route = payload.get("route")
    distractor = payload.get("distractor")
    inputs = payload.get("inputs")

    if not isinstance(route, str) or not isinstance(inputs, dict):
        return _route_unknown("stage17 route payload missing route/inputs")

    allowed = LANE_ROUTES.get(stage)
    if allowed is None:
        return _route_unknown(f"no route enum registered for stage {stage}")
    if route not in allowed:
        return _route_refuted(
            f"chosen route {route!r} is not a legal opening for {stage}",
            details=(f"allowed={sorted(allowed)!r}",),
        )

    # The trace's own route: atom must agree with the payload — a divergent
    # trace would teach a route the answer was not computed from.
    trace_route = _trace_route(problem)
    if trace_route != route:
        return _route_refuted(
            f"trace route {trace_route!r} disagrees with certified route {route!r}"
        )

    # The rejected distractor must be a real alternative opening surfaced in a
    # gate ✗ line. For multi-route lanes it must be one of the *other* legal
    # routes (a genuine competitor the answer would differ under); single-route
    # lanes reject a named illegal move instead.
    # A multi-route lane rejects EVERY other legal route (comma-joined, LANE_ROUTES order),
    # so the rejected set is decided by the route, not drawn.
    if not isinstance(distractor, str) or not distractor or distractor == route:
        return _route_refuted(
            f"distractor {distractor!r} is not a genuine alternative"
        )
    if len(allowed) > 1:
        competing = [r for r in allowed if r != route]
        if distractor.split(",") != competing:
            return _route_refuted(
                f"distractor {distractor!r} is not the competing legal routes {competing!r} of {stage}",
                details=(f"allowed={sorted(allowed)!r}",),
            )
    if not _has_distractor_gate(problem, distractor):
        return _route_refuted(
            f"trace has no gate ✗ line rejecting the distractor {distractor!r}"
        )

    # Independent recompute of the executed answer from the inputs, compared
    # against the stated answer (a tampered answer is refuted here).
    try:
        expected, _numeric = recompute(route, inputs)
    except RouteError as exc:
        return _route_refuted(f"route {route!r} is ill-posed on the given inputs: {exc}")
    except (KeyError, TypeError, ValueError) as exc:
        return _route_unknown(f"stage17 route inputs are malformed: {exc}")

    if str(problem.answer).strip() != expected:
        return _route_refuted(
            f"stated answer {problem.answer!r} disagrees with executed {route!r} result",
            details=(f"recomputed={expected!r}",),
        )

    return _route_verified(
        f"route {route!r} executed to the stated answer {expected!r}; "
        f"distractor {distractor!r} rejected",
        details=(f"stage={stage}", f"route={route}"),
    )


def _certify_exact_trace(lines: tuple[str, ...]) -> list[CertificationCheck]:
    selected = _selected_strategy(lines)
    first_move = _first_move(lines)
    selected_check = _selected_precondition_line(lines, selected)
    exact_rejects = _exact_reject_lines(lines)
    if selected is None or first_move is None or selected_check is None or not exact_rejects:
        return []

    atoms = _collect_atoms(lines)
    checks: list[CertificationCheck] = []
    if atoms.conflicts:
        return [
            refuted_check(
                id="stage17_mixed_strategy_atoms",
                backend=_BACKEND,
                kind=_KIND,
                message="mixed-strategy atom ledger contains contradictory truth values",
                details=atoms.conflicts,
            )
        ]

    checks.append(_check_first_move(selected, first_move))
    checks.append(_check_selected_preconditions(selected, selected_check, atoms.values))
    checks.extend(_check_rejected_preconditions(exact_rejects, atoms.values))
    return checks


def _selected_strategy(lines: tuple[str, ...]) -> str | None:
    choose = _first_prefixed(lines, "choice:") or _first_prefixed(lines, "choose_strategy:")
    if choose is not None:
        value = choose.split(":", 1)[1].strip()
        return value or None

    fit = _first_prefixed(lines, "check_fit:")
    if fit is not None:
        return _strategy_field_value(fit)
    return None


def _first_move(lines: tuple[str, ...]) -> str | None:
    line = _first_prefixed(lines, "first_move:")
    if line is None:
        return None
    value = line.removeprefix("first_move:").strip()
    return value or None


def _selected_precondition_line(lines: tuple[str, ...], selected: str | None) -> str | None:
    if selected is None:
        return None
    for line in lines:
        if not line.startswith("precondition_check:"):
            continue
        if not _parse_list_field(line, "requires"):
            continue
        explicit = _strategy_field_value(line)
        if explicit == selected or (explicit is None and "choice_valid" in line):
            return line
    return None


def _exact_reject_lines(lines: tuple[str, ...]) -> tuple[str, ...]:
    return tuple(
        line
        for line in lines
        if line.startswith("reject:") and _parse_list_field(line, "requires")
    )


def _collect_atoms(lines: tuple[str, ...]) -> _AtomState:
    values: dict[str, bool] = {}
    conflicts: list[str] = []

    def add(atom: str, value: bool) -> None:
        normalized = atom.strip()
        if not normalized:
            return
        previous = values.get(normalized)
        if previous is not None and previous is not value:
            conflicts.append(f"{normalized} is both {previous} and {value}")
            return
        values[normalized] = value

    for line in lines:
        for atom in _parse_list_field(line, "true"):
            add(atom, True)
        for atom in _parse_list_field(line, "false"):
            add(atom, False)
        for atom, raw_value in re.findall(r"\b([A-Za-z][A-Za-z0-9_]*)=(true|false)\b", line):
            add(atom, raw_value == "true")

    return _AtomState(values=values, conflicts=tuple(conflicts))


def _check_first_move(selected: str, first_move: str) -> CertificationCheck:
    allowed = _FIRST_MOVES.get(selected)
    if allowed is None:
        return unknown_check(
            id="stage17_mixed_strategy_first_move",
            backend=_BACKEND,
            kind=_KIND,
            message=f"no exact first-move oracle is registered for selected strategy {selected!r}",
        )
    if allowed and first_move not in allowed:
        return refuted_check(
            id="stage17_mixed_strategy_first_move",
            backend=_BACKEND,
            kind=_KIND,
            message=f"first_move {first_move!r} does not match selected strategy {selected!r}",
            details=(f"allowed={sorted(allowed)!r}",),
        )
    if not allowed and not _first_move_pattern_matches(selected, first_move):
        return refuted_check(
            id="stage17_mixed_strategy_first_move",
            backend=_BACKEND,
            kind=_KIND,
            message=f"first_move {first_move!r} does not match selected strategy {selected!r}",
        )
    return verified_check(
        id="stage17_mixed_strategy_first_move",
        backend=_BACKEND,
        kind=_KIND,
        message=f"first_move {first_move!r} matches selected strategy {selected!r}",
    )


def _first_move_pattern_matches(selected: str, first_move: str) -> bool:
    if selected == "inequality_bound":
        return bool(re.fullmatch(r"\(x-sqrt\(\d[\d,]*\)\)\^2>=0", first_move))
    if selected == "algebraic_solve":
        return bool(re.fullmatch(r"x(?:[+-]\d[\d,]*)?=0", first_move))
    if selected == "residue_invariant":
        return bool(re.fullmatch(r"start mod 3=\d", first_move))
    if selected == "parity_invariant":
        return bool(re.fullmatch(r"start mod 2=\d", first_move))
    if selected == "repeated_inner_substitution":
        return bool(re.fullmatch(r"set u=x(?:[+-]\d[\d,]*)?", first_move))
    return False


def _check_selected_preconditions(
    selected: str,
    line: str,
    atoms: dict[str, bool],
) -> CertificationCheck:
    required = _parse_list_field(line, "requires")
    missing = tuple(atom for atom in required if atom not in atoms)
    false_atoms = tuple(atom for atom in required if atoms.get(atom) is False)
    if missing:
        return unknown_check(
            id="stage17_mixed_strategy_selected_preconditions",
            backend=_BACKEND,
            kind=_KIND,
            message=f"selected strategy {selected!r} has preconditions with no atom values",
            details=missing,
        )
    if false_atoms:
        return refuted_check(
            id="stage17_mixed_strategy_selected_preconditions",
            backend=_BACKEND,
            kind=_KIND,
            message=f"selected strategy {selected!r} has false required preconditions",
            details=false_atoms,
        )
    return verified_check(
        id="stage17_mixed_strategy_selected_preconditions",
        backend=_BACKEND,
        kind=_KIND,
        message=f"selected strategy {selected!r} has all required preconditions true",
        details=tuple(required),
    )


def _check_rejected_preconditions(
    reject_lines: tuple[str, ...],
    atoms: dict[str, bool],
) -> list[CertificationCheck]:
    checks: list[CertificationCheck] = []
    for index, line in enumerate(reject_lines):
        rejected = _rejected_strategy(line)
        required = _parse_list_field(line, "requires")
        missing = tuple(atom for atom in required if atom not in atoms)
        false_atoms = tuple(atom for atom in required if atoms.get(atom) is False)
        check_id = f"stage17_mixed_strategy_reject_{index}"
        if missing:
            checks.append(
                unknown_check(
                    id=check_id,
                    backend=_BACKEND,
                    kind=_KIND,
                    message=f"rejected distractor {rejected!r} has preconditions with no atom values",
                    details=missing,
                )
            )
        elif not false_atoms:
            checks.append(
                refuted_check(
                    id=check_id,
                    backend=_BACKEND,
                    kind=_KIND,
                    message=f"rejected distractor {rejected!r} has no false required precondition",
                    details=tuple(required),
                )
            )
        else:
            checks.append(
                verified_check(
                    id=check_id,
                    backend=_BACKEND,
                    kind=_KIND,
                    message=f"rejected distractor {rejected!r} is blocked by false precondition atoms",
                    details=false_atoms,
                )
            )
    return checks


def _rejected_strategy(line: str) -> str:
    payload = line.removeprefix("reject:").strip()
    return payload.split(";", 1)[0].strip()


def _field_value(line: str, key: str) -> str | None:
    match = re.search(rf"(?:^|[;,\s]){re.escape(key)}=([^;,\s]+)", line)
    if match is None:
        return None
    return match.group(1).strip()


def _strategy_field_value(line: str) -> str | None:
    return _field_value(line, "choice") or _field_value(line, "selected") or _field_value(line, "accepted")


def _parse_list_field(line: str, key: str) -> tuple[str, ...]:
    match = re.search(rf"(?:^|[;,\s]){re.escape(key)}=\{{([^}}]*)\}}", line)
    if match is None:
        return ()
    return tuple(part.strip() for part in match.group(1).split(",") if part.strip())


def _first_prefixed(lines: tuple[str, ...], prefix: str) -> str | None:
    return next((line for line in lines if line.startswith(prefix)), None)
