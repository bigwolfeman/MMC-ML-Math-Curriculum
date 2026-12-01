"""Deterministic executor for the typed-IR relation DAG.

Relations are executed in listed order, which the record contract requires
to already be a topological order (every input defined before use — the
defined-before-use validator enforces this; the executor fail-closes on any
violation it encounters). No ``eval``: expressions are safe trees evaluated
exactly over ``Fraction``.

Each relation execution also produces its canonical *numeric compute line*
(``48 ÷ 2 = 24``) — the bare-arithmetic tail of the rendered trace. This is
the single source of truth for ``proof_steps``: generators call
:func:`derive_proof_steps`, and the dead-step validator requires a record's
stored ``proof_steps`` to equal these lines exactly.
"""

from __future__ import annotations

from dataclasses import dataclass
from fractions import Fraction
from typing import Mapping

from olympiad_data.ir.expr import (
    IREvaluationError,
    evaluate,
    free_variables,
    parse_expression,
    render_expression,
    substitute_numeric,
)
from olympiad_data.ir.schema import IRRecord
from olympiad_data.ir.values import IRValueError, format_number, parse_number

__all__ = [
    "IRExecutionError",
    "ComputeStep",
    "ExecutionResult",
    "execute_record",
    "derive_proof_steps",
    "answer_matches",
]


class IRExecutionError(RuntimeError):
    """Raised by helpers that require successful execution."""


@dataclass(frozen=True, slots=True)
class ComputeStep:
    """One executed relation: symbolic form, numeric line, exact value."""

    target: str
    expression: str
    numeric_line: str
    value: Fraction


@dataclass(frozen=True, slots=True)
class ExecutionResult:
    """Outcome of executing a record's relation DAG (never raises)."""

    ok: bool
    env: Mapping[str, Fraction]
    steps: tuple[ComputeStep, ...]
    answer_value: Fraction | None
    error: str | None = None

    @property
    def answer_text(self) -> str | None:
        if self.answer_value is None:
            return None
        return format_number(self.answer_value)


def _failure(
    env: dict[str, Fraction],
    steps: list[ComputeStep],
    error: str,
) -> ExecutionResult:
    return ExecutionResult(
        ok=False,
        env=env,
        steps=tuple(steps),
        answer_value=None,
        error=error,
    )


def execute_record(record: IRRecord) -> ExecutionResult:
    """Execute facts + relations in order; capture failures fail-closed."""

    env: dict[str, Fraction] = {}
    steps: list[ComputeStep] = []

    for fact in record.facts:
        if fact.name in env:
            return _failure(env, steps, f"duplicate fact name {fact.name!r}")
        env[fact.name] = fact.value

    for relation in record.relations:
        if relation.target in env:
            return _failure(
                env,
                steps,
                f"relation target {relation.target!r} redefines an "
                "existing name",
            )
        tree = parse_expression(relation.expression)
        missing = [name for name in free_variables(tree) if name not in env]
        if missing:
            return _failure(
                env,
                steps,
                f"relation {relation.target!r} uses undefined name(s) "
                f"{missing} (defined-before-use violation)",
            )
        try:
            value = evaluate(tree, env)
            numeric_line = (
                f"{render_expression(substitute_numeric(tree, env))} "
                f"= {format_number(value)}"
            )
        except IREvaluationError as exc:
            return _failure(
                env, steps, f"relation {relation.target!r}: {exc}"
            )
        env[relation.target] = value
        steps.append(
            ComputeStep(
                target=relation.target,
                expression=relation.expression,
                numeric_line=numeric_line,
                value=value,
            )
        )

    if record.query not in env:
        return _failure(
            env, steps, f"query {record.query!r} is never defined"
        )
    return ExecutionResult(
        ok=True,
        env=env,
        steps=tuple(steps),
        answer_value=env[record.query],
    )


def derive_proof_steps(record: IRRecord) -> tuple[str, ...]:
    """Canonical numeric compute lines for a record (raises on failure)."""

    result = execute_record(record)
    if not result.ok:
        raise IRExecutionError(
            f"{record.problem_id}: cannot derive proof steps: {result.error}"
        )
    return tuple(step.numeric_line for step in result.steps)


def answer_matches(record: IRRecord, result: ExecutionResult) -> bool:
    """Whether the executed query value equals the stated answer, exactly."""

    if not result.ok or result.answer_value is None:
        return False
    try:
        stated = parse_number(record.answer)
    except IRValueError:
        return False
    return stated == result.answer_value
