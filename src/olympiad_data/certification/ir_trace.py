"""Certification for the typed-IR bridge band (85): real NL questions, IR traces.

`verify_strategy_trace` cannot verify these traces and must not be asked to. The
IR grammar is ``given: / derive: / goal: / <arithmetic> / answer:`` — it has no
tactic line (``recognize:``/``route:``/``use:``) and no ``check:`` line, both of
which that validator requires, so it refutes every band-85 trace on shape alone.

The fix is NOT three more entries in ``STRATEGY_DSL_PREFIXES``. That validator is
structural: it would confirm the line prefixes and nothing else, and the answer
would then be "certified" by ``_symbolic_answer_check`` comparing the generator's
answer to the generator's own metadata — a tautology, exactly the failure mode
the audit ledger keeps re-finding.

The IR record already carries a strictly stronger battery
(``ir.validators.certify_ir``): the executor re-runs the DAG from the grounded
facts, every non-world-constant fact must be a real span of the question, no
relation may sit off the query path, and each live fact is perturbed to prove the
answer responds to it. Band 85 routes there.

Crucially this verifies the SHIPPED TRACE, not just the payload: the trace lines
are re-parsed and the recovered record must carry the identical semantic
signature. A payload that certifies while the rendered trace says something else
is refuted.

Two lanes, because two views reach the curriculum:

* full-trace lane (``ViewKind.NATURAL``) — the trace is the whole IR rendering,
  so it round-trips through ``parse_trace`` and is compared by signature.
* compute-replay lane (``ViewKind.FORMAL``) — the IR header IS the question, so
  the trace is only the executor's compute tail; it is compared line-for-line
  against ``derive_proof_steps``.
"""

from __future__ import annotations

from dataclasses import dataclass, field

from olympiad_data.certification.report import CertificationCheck
from olympiad_data.generators.base import Problem
from olympiad_data.generators.cert_payload import decode_cert_payload
from olympiad_data.traces.tools import VerificationResult

__all__ = [
    "IR_BRIDGE_PARENT_STAGES",
    "IRTraceValidationReport",
    "is_ir_bridge_certification_stage",
    "verify_ir_trace",
]


#: Parent stages whose traces are typed-IR renderings rather than strategy DSL.
IR_BRIDGE_PARENT_STAGES = frozenset({"85"})


def is_ir_bridge_certification_stage(stage: int | str) -> bool:
    """Whether ``stage`` belongs to the typed-IR bridge band."""

    return str(stage).split(".", 1)[0] in IR_BRIDGE_PARENT_STAGES


@dataclass(frozen=True)
class IRTraceValidationReport:
    """Trace-report surface the certifier consumes, for the IR grammar.

    Field names mirror :class:`~olympiad_data.traces.strategy.StrategyTraceValidationReport`
    because ``certifier.build_certification_report`` reads them positionally by
    attribute; ``mode`` is what makes the emitted check say "ir trace is valid".
    """

    valid: bool
    errors: tuple[str, ...] = ()
    warnings: tuple[str, ...] = ()
    checked_steps: int = 0
    strategy_key: str | None = None
    solver_results: tuple[VerificationResult, ...] = ()
    ir_checks: tuple[CertificationCheck, ...] = field(default=())
    mode: str = "ir"

    def raise_for_errors(self) -> None:
        if not self.valid:
            raise ValueError("; ".join(self.errors))


def _reject(message: str, checked: int = 0) -> IRTraceValidationReport:
    return IRTraceValidationReport(
        valid=False, errors=(message,), checked_steps=checked
    )


def verify_ir_trace(problem: Problem) -> IRTraceValidationReport:
    """Verify a band-85 problem against the certified IR record it ships with."""

    # Lazy: keeps `olympiad_data.ir` off the import path of every other band.
    from olympiad_data.ir.executor import derive_proof_steps
    from olympiad_data.ir.render import parse_trace
    from olympiad_data.ir.serialize import record_from_dict
    from olympiad_data.ir.validators import certify_ir

    lines = tuple(str(step.content).strip() for step in problem.steps)
    if not lines:
        return _reject("trace must contain at least one step")

    payload = decode_cert_payload(getattr(problem, "cert_payload", None))
    if not payload:
        return _reject(
            "band 85 problem carries no cert_payload; the IR record is the only "
            "verifier for this grammar",
            len(lines),
        )
    try:
        record = record_from_dict(payload)
    except Exception as exc:  # noqa: BLE001 - fail closed with the reason
        return _reject(
            f"cert_payload is not a decodable IRRecord: "
            f"{type(exc).__name__}: {exc}",
            len(lines),
        )

    report = certify_ir(record)
    ir_checks = tuple(report.to_certification_checks())
    errors: list[str] = []
    if not report.accepted:
        errors.extend(
            f"{check.id}: {check.reason}"
            for check in report.checks
            if not check.passed
        )

    if str(problem.answer).strip() != str(record.answer).strip():
        errors.append(
            f"shipped answer {problem.answer!r} != certified record answer "
            f"{record.answer!r}"
        )

    # Discriminate on `goal:`, not on a leading `given:`. A record whose every
    # quantity is a spelled cardinal ("two boxes of fourteen pencils") grounds
    # them as relation literals rather than facts, so it has NO given: lines and
    # its natural trace opens on `derive:`. Those became possible when the
    # provenance allowlist learned cardinals (2026-08-11), and the old leading-
    # given check mis-routed them into the compute-replay lane, which refused
    # them for not being their own proof steps. `render_trace` always emits
    # exactly one `goal:`; the FORMAL compute tail never does.
    if any(line.startswith("goal:") for line in lines):
        errors.extend(_check_full_trace(lines, record, parse_trace))
    else:
        errors.extend(_check_compute_replay(lines, record, derive_proof_steps))

    return IRTraceValidationReport(
        valid=not errors,
        errors=tuple(errors),
        checked_steps=len(lines),
        strategy_key=record.query,
        ir_checks=ir_checks,
    )


def _check_full_trace(lines, record, parse_trace) -> list[str]:
    """The rendered trace must re-parse to the record it claims to derive."""

    try:
        parsed = parse_trace("\n".join(lines))
    except Exception as exc:  # noqa: BLE001 - a strict parser; report the reason
        return [f"trace does not parse as an IR rendering: {type(exc).__name__}: {exc}"]
    if parsed.semantic_signature() != record.semantic_signature():
        return [
            "rendered trace does not carry the certified record's semantic "
            "signature (the shipped trace derives something else)"
        ]
    return []


def _check_compute_replay(lines, record, derive_proof_steps) -> list[str]:
    """The compute tail must be exactly what the executor derives, plus answer."""

    expected = tuple(derive_proof_steps(record)) + (f"answer: {record.answer}",)
    if tuple(lines) == expected:
        return []
    for index, (got, want) in enumerate(zip(lines, expected)):
        if got != want:
            return [
                f"compute-replay step {index} is {got!r}, executor derives {want!r}"
            ]
    return [
        f"compute-replay has {len(lines)} lines, executor derives {len(expected)}"
    ]
