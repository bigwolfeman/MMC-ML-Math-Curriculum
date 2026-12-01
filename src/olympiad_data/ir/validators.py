"""Fail-closed certification validators for typed IR records.

Implements every certification check from PLAN.md "Training record
contract". Each validator is a pure function ``IRRecord -> IRCheck`` with a
structured pass/fail and a concrete reason; :func:`certify_ir` runs the full
battery and returns an :class:`IRValidationReport` that mirrors the
conventions of :mod:`olympiad_data.certification` (fail-closed,
``raise_for_rejection``, bridgeable to ``CertificationCheck``).

Design notes tied to observed failure modes (GPT/Codex audit of the old
``react_bridge`` PaD converter, 2026-07-09):

- *derived-value-as-given* (teacher CoT intermediates emitted as ``given:``
  with generic ``vN`` names): primarily caught by :func:`validate_grounding`
  (no question span can be produced for a derived value);
  :func:`validate_no_derived_as_given` additionally catches the case where
  the derivation IS present in the DAG and its result is re-injected as an
  ungrounded input fact, and any fact/target name shadowing.
- *spurious constant structure* (record "executes" but the answer never
  depended on the inputs): caught by :func:`validate_perturbation`.
- *renderer drift* (trace text no longer expresses the typed record):
  caught by :func:`validate_round_trip`.
"""

from __future__ import annotations

from dataclasses import dataclass
from fractions import Fraction

from olympiad_data.ir.executor import (
    answer_matches,
    execute_record,
)
from olympiad_data.ir.expr import free_variables, literal_uses, parse_expression
from olympiad_data.ir.provenance import literal_grounding_problem
from olympiad_data.ir.render import IRParseError, parse_trace, render_trace
from olympiad_data.ir.schema import Fact, IRRecord, ProvenanceKind
from olympiad_data.ir.values import (
    NUMBER_TOKEN_RE,
    IRValueError,
    format_number,
    parse_number,
)

__all__ = [
    "IRCheck",
    "IRValidationReport",
    "validate_execution",
    "validate_defined_before_use",
    "validate_grounding",
    "validate_literal_grounding",
    "validate_no_derived_as_given",
    "validate_no_dead_steps",
    "validate_perturbation",
    "validate_round_trip",
    "certify_ir",
    "ALL_VALIDATORS",
    "PERTURBATION_DELTAS",
]


@dataclass(frozen=True, slots=True)
class IRCheck:
    """One validator outcome (mirrors certification.CertificationCheck)."""

    id: str
    passed: bool
    reason: str
    details: tuple[str, ...] = ()


@dataclass(frozen=True, slots=True)
class IRValidationReport:
    """Full certification outcome for one IR record."""

    problem_id: str
    checks: tuple[IRCheck, ...]

    @property
    def accepted(self) -> bool:
        return all(check.passed for check in self.checks)

    def failed_checks(self) -> tuple[IRCheck, ...]:
        return tuple(check for check in self.checks if not check.passed)

    def raise_for_rejection(self) -> None:
        if self.accepted:
            return
        detail = "; ".join(
            f"{check.id}: {check.reason}" for check in self.failed_checks()[:6]
        )
        raise ValueError(
            f"IR record {self.problem_id!r} failed certification: {detail}"
        )

    def to_certification_checks(self):
        """Bridge into the existing certification report vocabulary.

        Lazy import: keeps ``olympiad_data.ir`` stdlib-only unless the caller
        actually integrates with the problem-certification pipeline.
        """

        from olympiad_data.certification.report import CertificationCheck
        from olympiad_data.traces.tools.obligations import VerificationStatus

        return tuple(
            CertificationCheck(
                id=check.id,
                backend="ir",
                kind="typed_ir",
                status=(
                    VerificationStatus.VERIFIED
                    if check.passed
                    else VerificationStatus.REFUTED
                ),
                message=check.reason,
                details=check.details,
            )
            for check in self.checks
        )


def _passed(check_id: str, reason: str = "ok") -> IRCheck:
    return IRCheck(id=check_id, passed=True, reason=reason)


def _failed(check_id: str, reason: str, details: tuple[str, ...] = ()) -> IRCheck:
    return IRCheck(id=check_id, passed=False, reason=reason, details=details)


# --------------------------------------------------------------------------
# 1. Execute the relation DAG and recover the answer
# --------------------------------------------------------------------------


def validate_execution(record: IRRecord) -> IRCheck:
    check_id = "ir_execute_recovers_answer"
    result = execute_record(record)
    if not result.ok:
        return _failed(check_id, f"DAG execution failed: {result.error}")
    if not answer_matches(record, result):
        return _failed(
            check_id,
            f"executed query {record.query!r} = {result.answer_text}, "
            f"stated answer is {record.answer!r}",
        )
    return _passed(check_id, f"{record.query} = {result.answer_text}")


# --------------------------------------------------------------------------
# 2. Every relation input is defined before use
# --------------------------------------------------------------------------


def validate_defined_before_use(record: IRRecord) -> IRCheck:
    check_id = "ir_defined_before_use"
    problems: list[str] = []
    defined: set[str] = set()
    for fact in record.facts:
        if fact.name in defined:
            problems.append(f"duplicate fact name {fact.name!r}")
        defined.add(fact.name)
    for relation in record.relations:
        if relation.target in defined:
            problems.append(
                f"relation target {relation.target!r} redefines an "
                "existing name"
            )
        used = free_variables(parse_expression(relation.expression))
        for name in used:
            if name not in defined:
                problems.append(
                    f"relation {relation.target!r} uses {name!r} before "
                    "it is defined"
                )
        defined.add(relation.target)
    if record.query not in {rel.target for rel in record.relations}:
        problems.append(
            f"query {record.query!r} is not a relation target "
            "(the query must be one derived target)"
        )
    if problems:
        return _failed(check_id, problems[0], details=tuple(problems))
    return _passed(check_id)


# --------------------------------------------------------------------------
# 3. Every non-world-constant fact is grounded in the question
# --------------------------------------------------------------------------


def _grounding_problem(fact: Fact, question: str) -> str | None:
    """None if the fact is grounded; otherwise the concrete reason."""

    prov = fact.provenance
    if prov is None:
        return f"fact {fact.name!r} has no provenance"
    if prov.kind is ProvenanceKind.WORLD_CONSTANT:
        return None
    if prov.end > len(question):
        return (
            f"fact {fact.name!r} span [{prov.start}, {prov.end}) exceeds "
            f"question length {len(question)}"
        )
    span = question[prov.start : prov.end]
    if span != prov.text:
        return (
            f"fact {fact.name!r} span text {prov.text!r} does not match "
            f"question[{prov.start}:{prov.end}] == {span!r}"
        )
    for token in NUMBER_TOKEN_RE.findall(prov.text):
        try:
            if parse_number(token) == fact.value:
                return None
        except IRValueError:  # pragma: no cover - regex guarantees parse
            continue
    return (
        f"fact {fact.name!r} span {prov.text!r} contains no number equal "
        f"to its value {format_number(fact.value)}"
    )


def validate_grounding(record: IRRecord) -> IRCheck:
    check_id = "ir_facts_grounded"
    problems = [
        problem
        for fact in record.facts
        if (problem := _grounding_problem(fact, record.natural_question))
        is not None
    ]
    if problems:
        return _failed(check_id, problems[0], details=tuple(problems))
    return _passed(check_id)


# --------------------------------------------------------------------------
# 4. Every numeric relation leaf has typed semantic provenance
# --------------------------------------------------------------------------

def validate_literal_grounding(record: IRRecord) -> IRCheck:
    check_id = "ir_relation_literals_grounded"
    problems: list[str] = []
    for relation in record.relations:
        uses = literal_uses(parse_expression(relation.expression))
        bindings = relation.literal_provenance
        if len(bindings) != len(uses):
            problems.append(
                f"relation {relation.target!r} has {len(uses)} numeric "
                f"literal(s) but {len(bindings)} provenance binding(s)"
            )
            continue
        for index, (use, item) in enumerate(zip(uses, bindings)):
            label = f"relation {relation.target!r} literal[{index}]"
            if item.value != use.value:
                problems.append(
                    f"{label} binds {format_number(item.value)} but expression "
                    f"contains {format_number(use.value)}"
                )
                continue
            problem = literal_grounding_problem(
                item, record.natural_question, label, use
            )
            if problem is not None:
                problems.append(problem)
    if problems:
        return _failed(check_id, problems[0], details=tuple(problems))
    return _passed(check_id)


# --------------------------------------------------------------------------
# 5. No intermediate result mislabeled as an input fact
# --------------------------------------------------------------------------


def validate_no_derived_as_given(record: IRRecord) -> IRCheck:
    check_id = "ir_no_derived_as_given"
    problems: list[str] = []
    targets = set(record.relation_targets())
    for fact in record.facts:
        if fact.name in targets:
            problems.append(
                f"fact {fact.name!r} shares its name with a relation "
                "target — an intermediate labeled as given"
            )
    result = execute_record(record)
    if not result.ok:
        problems.append(
            f"cannot evaluate derived values (execution failed: "
            f"{result.error})"
        )
    else:
        derived_values = {step.value for step in result.steps}
        for fact in record.facts:
            if fact.value not in derived_values:
                continue
            if _grounding_problem(fact, record.natural_question) is not None:
                problems.append(
                    f"fact {fact.name!r} = {format_number(fact.value)} "
                    "equals a DAG intermediate and is not grounded in the "
                    "question — derived value mislabeled as an input fact"
                )
    if problems:
        return _failed(check_id, problems[0], details=tuple(problems))
    return _passed(check_id)


# --------------------------------------------------------------------------
# 6. No dead relation, fact, or proof step
# --------------------------------------------------------------------------


def _live_names(record: IRRecord) -> set[str]:
    """Names (facts + targets) reachable backward from the query."""

    dependencies = {
        rel.target: free_variables(parse_expression(rel.expression))
        for rel in record.relations
    }
    live: set[str] = set()
    frontier = [record.query]
    while frontier:
        name = frontier.pop()
        if name in live:
            continue
        live.add(name)
        frontier.extend(dependencies.get(name, ()))
    return live


def validate_no_dead_steps(record: IRRecord) -> IRCheck:
    check_id = "ir_no_dead_steps"
    problems: list[str] = []
    live = _live_names(record)
    for relation in record.relations:
        if relation.target not in live:
            problems.append(
                f"relation {relation.target!r} does not contribute to the "
                f"query {record.query!r}"
            )
    for fact in record.facts:
        if fact.name not in live:
            problems.append(
                f"fact {fact.name!r} is never used on the path to the "
                f"query {record.query!r}"
            )
    result = execute_record(record)
    if not result.ok:
        problems.append(
            f"cannot check proof steps (execution failed: {result.error})"
        )
    else:
        expected = tuple(step.numeric_line for step in result.steps)
        if record.proof_steps != expected:
            problems.append(
                "proof_steps do not equal the executor-derived compute "
                f"lines: stored {list(record.proof_steps)!r} != derived "
                f"{list(expected)!r}"
            )
    if problems:
        return _failed(check_id, problems[0], details=tuple(problems))
    return _passed(check_id)


# --------------------------------------------------------------------------
# 7. Numeric-leaf perturbation
# --------------------------------------------------------------------------

PERTURBATION_DELTAS: tuple[Fraction, ...] = (
    Fraction(1),
    Fraction(2),
    Fraction(5),
)


def validate_perturbation(record: IRRecord) -> IRCheck:
    """Perturb each live input fact; the DAG must still execute and the
    answer must respond (catches spurious/constant structure)."""

    check_id = "ir_perturbation"
    base = execute_record(record)
    if not base.ok:
        return _failed(
            check_id, f"base execution failed: {base.error}"
        )
    problems: list[str] = []
    live = _live_names(record)
    for fact in record.facts:
        if fact.name not in live:
            continue  # dead facts are validator 5's finding
        executed = 0
        changed = 0
        for delta in PERTURBATION_DELTAS:
            perturbed = record.with_fact_value(fact.name, fact.value + delta)
            result = execute_record(perturbed)
            if not result.ok:
                continue
            executed += 1
            if result.answer_value != base.answer_value:
                changed += 1
        if executed == 0:
            problems.append(
                f"no perturbation of fact {fact.name!r} executes "
                f"(deltas {[str(d) for d in PERTURBATION_DELTAS]})"
            )
        elif changed == 0:
            problems.append(
                f"perturbing fact {fact.name!r} never changes the answer — "
                "the query does not actually depend on this input"
            )
    if problems:
        return _failed(check_id, problems[0], details=tuple(problems))
    return _passed(check_id)


# --------------------------------------------------------------------------
# 8. Render -> parse round-trip recovers the same typed IR
# --------------------------------------------------------------------------


def validate_round_trip(record: IRRecord) -> IRCheck:
    check_id = "ir_round_trip"
    rendered = render_trace(record)
    try:
        recovered = parse_trace(
            rendered,
            problem_id=record.problem_id,
            natural_question=record.natural_question,
        )
    except IRParseError as exc:
        return _failed(check_id, f"rendered trace does not parse: {exc}")
    if recovered.semantic_signature() != record.semantic_signature():
        return _failed(
            check_id,
            "parsed IR differs from source IR on the renderable "
            "projection (facts/relations/query/proof_steps/answer)",
            details=(
                f"source:    {record.semantic_signature()!r}",
                f"recovered: {recovered.semantic_signature()!r}",
            ),
        )
    re_rendered = render_trace(recovered)
    if re_rendered != rendered:
        return _failed(
            check_id,
            "render(parse(render(ir))) is not textually stable",
            details=(rendered, re_rendered),
        )
    return _passed(check_id)


# --------------------------------------------------------------------------
# Battery
# --------------------------------------------------------------------------

ALL_VALIDATORS = (
    validate_defined_before_use,
    validate_execution,
    validate_grounding,
    validate_literal_grounding,
    validate_no_derived_as_given,
    validate_no_dead_steps,
    validate_perturbation,
    validate_round_trip,
)


def certify_ir(record: IRRecord) -> IRValidationReport:
    """Run every PLAN.md certification check; fail-closed."""

    return IRValidationReport(
        problem_id=record.problem_id,
        checks=tuple(validator(record) for validator in ALL_VALIDATORS),
    )
