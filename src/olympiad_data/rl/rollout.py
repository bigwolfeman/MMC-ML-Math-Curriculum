"""Runtime execution for compiled RL rollout graphs."""

from __future__ import annotations

import re
import uuid
from dataclasses import dataclass
from typing import Callable, Mapping, Protocol, runtime_checkable

from olympiad_data.rl.schema import (
    Artifact,
    ArtifactType,
    CompiledRolloutGraph,
    CreditEvent,
    CreditMask,
    GateCheck,
    GateReport,
    GateStatus,
    PhaseExecutionRecord,
    PhaseKind,
    PhaseStatus,
    PolicyCallPhaseSpec,
    RolloutRecord,
    SourceProvenance,
    TerminalStatus,
    TerminatePhaseSpec,
    TokenLogprobTrace,
    TokenSpan,
    VerifierPhaseSpec,
    Visibility,
)
from olympiad_data.core.record_format import RecordFormatConfig, last_boxed_content
from olympiad_data.rl.answers import (
    AnswerKey,
    AnswerParseFailure,
    AnswerSource,
    JudgementStatus,
    PolicyAnswer,
    ToolObservation,
    judge,
    read_answer,
    reader_format,
)
from olympiad_data.rl.security import sensitive_values_from_artifacts
from olympiad_data.training.grading import normalize_answer


@dataclass(frozen=True, slots=True)
class RolloutTask:
    recipe_id: str
    problem: str
    answer: str
    stage_id: str | None = None
    problem_type: str | None = None
    seed: int | None = None
    # The typed gold (``rl.answers.AnswerKey``): the lane's answer typing and,
    # for a Lean row, the gold program. With a key, ``answer_exact`` judges
    # through the typed comparator; without one, by ``normalize_answer`` as
    # before. A tool-record answer needs a key.
    answer_key: AnswerKey | None = None

    def __post_init__(self) -> None:
        if self.answer_key is not None and self.answer_key.answer != self.answer:
            raise ValueError(
                f"task {self.recipe_id!r}: the answer key holds another answer than the task"
            )


@dataclass(frozen=True, slots=True)
class PolicyOutput:
    text: str
    prompt_token_ids: tuple[int, ...] = ()
    completion_token_ids: tuple[int, ...] = ()
    train_trace: TokenLogprobTrace | None = None


@runtime_checkable
class PolicyRuntime(Protocol):
    def generate(
        self,
        *,
        phase_id: str,
        policy_id: str,
        prompt: str,
        max_tokens: int,
        generation_profile: str | None = None,
    ) -> PolicyOutput:
        raise NotImplementedError("PolicyRuntime implementations must provide generate()")


@dataclass(frozen=True, slots=True)
class ParseResult:
    ok: bool
    artifacts: Mapping[str, object]
    error: str | None = None


ParserFn = Callable[[str, Mapping[str, str]], ParseResult]
GateFn = Callable[[Mapping[str, Artifact]], GateCheck]


class ScriptedPolicyRuntime:
    """Deterministic policy runtime keyed by phase ID for executor tests."""

    def __init__(self, outputs: Mapping[str, str]):
        self.outputs = dict(outputs)

    def generate(
        self,
        *,
        phase_id: str,
        policy_id: str,
        prompt: str,
        max_tokens: int,
        generation_profile: str | None = None,
    ) -> PolicyOutput:
        if phase_id not in self.outputs:
            raise RuntimeError(f"no scripted output for phase {phase_id!r}")
        text = self.outputs[phase_id]
        if len(text.split()) > max_tokens:
            raise RuntimeError(f"scripted output for phase {phase_id!r} exceeds max_tokens")
        return PolicyOutput(text=text)


class RolloutExecutor:
    """Execute one compiled rollout graph against a task."""

    def __init__(
        self,
        graph: CompiledRolloutGraph,
        *,
        policy_runtime: PolicyRuntime,
        parsers: Mapping[str, ParserFn],
        gates: Mapping[str, GateFn],
    ):
        self.graph = graph
        self.policy_runtime = policy_runtime
        self.parsers = dict(parsers)
        self.gates = dict(gates)
        self._token_cursor = 0

    def execute(self, task: RolloutTask) -> RolloutRecord:
        artifacts: dict[str, Artifact] = {
            "source.problem": Artifact(
                ref="source.problem",
                type=ArtifactType.PROBLEM,
                visibility=Visibility.PUBLIC,
                value=task.problem,
                produced_by="source",
            ),
            "source.answer": Artifact(
                ref="source.answer",
                type=ArtifactType.ANSWER,
                visibility=Visibility.HIDDEN,
                value=task.answer,
                produced_by="source",
            ),
            "source.task": Artifact(
                ref="source.task",
                type=ArtifactType.TASK,
                visibility=Visibility.HIDDEN,
                value=task,
                produced_by="source",
            ),
        }
        phase_records: list[PhaseExecutionRecord] = []
        gate_reports: dict[str, GateReport] = {}
        phase_statuses: dict[str, PhaseStatus] = {}
        token_spans: dict[str, TokenSpan] = {}
        current = self.graph.spec.start
        terminal_status = TerminalStatus.ERROR

        for _ in range(len(self.graph.spec.phases) + 1):
            phase = self.graph.spec.phases[current]
            if isinstance(phase, PolicyCallPhaseSpec):
                record, next_phase = self._execute_policy_phase(
                    phase,
                    task,
                    artifacts,
                    phase_statuses,
                    token_spans,
                )
            elif isinstance(phase, VerifierPhaseSpec):
                record, next_phase = self._execute_verifier_phase(
                    phase,
                    artifacts,
                    phase_statuses,
                    gate_reports,
                )
            elif isinstance(phase, TerminatePhaseSpec):
                terminal_status = phase.status
                record = PhaseExecutionRecord(
                    id=phase.id,
                    kind=PhaseKind.TERMINATE,
                    policy=None,
                    status=PhaseStatus.COMPLETED,
                    input_refs=(),
                    output_refs=(),
                    next_phase=None,
                )
                phase_records.append(record)
                break
            else:
                record = self._error_record(current, "unsupported phase kind")
                next_phase = None

            phase_records.append(record)
            if record.status is PhaseStatus.ERROR:
                terminal_status = TerminalStatus.ERROR
                break
            if next_phase is None:
                terminal_status = TerminalStatus.ERROR
                break
            current = next_phase
        else:
            phase_records.append(self._error_record(current, "phase limit exceeded"))
            terminal_status = TerminalStatus.ERROR

        credit_events = self._credit_events(
            terminal_status=terminal_status,
            phase_statuses=phase_statuses,
            gate_reports=gate_reports,
            token_spans=token_spans,
        )
        exported = tuple(
            artifact
            for artifact in artifacts.values()
            if artifact.visibility in {Visibility.PUBLIC, Visibility.SANITIZED}
        )
        sensitive_values = sensitive_values_from_artifacts(artifacts.values())
        hidden_count = sum(
            1
            for artifact in artifacts.values()
            if artifact.visibility in {Visibility.HIDDEN, Visibility.TRAIN_ONLY}
        )
        return RolloutRecord(
            rollout_id=str(uuid.uuid4()),
            recipe_id=task.recipe_id,
            rollout_graph_id=self.graph.spec.id,
            source_provenance=SourceProvenance(
                recipe_id=task.recipe_id,
                stage_id=task.stage_id,
                problem_type=task.problem_type,
                seed=task.seed,
            ),
            terminal_status=terminal_status,
            phases=tuple(phase_records),
            credit_events=tuple(credit_events),
            exported_artifacts=exported,
            hidden_artifact_count=hidden_count,
            sensitive_values=sensitive_values,
        )

    def _execute_policy_phase(
        self,
        phase: PolicyCallPhaseSpec,
        task: RolloutTask,
        artifacts: dict[str, Artifact],
        phase_statuses: dict[str, PhaseStatus],
        token_spans: dict[str, TokenSpan],
    ) -> tuple[PhaseExecutionRecord, str | None]:
        input_refs = tuple(phase.inputs.values())
        try:
            inputs = self._resolve_inputs(input_refs, artifacts, allow_hidden=False)
            prompt = self._render_prompt(phase.prompt_template, inputs)
            output = self.policy_runtime.generate(
                phase_id=phase.id,
                policy_id=phase.policy,
                prompt=prompt,
                max_tokens=phase.max_tokens,
                generation_profile=self.graph.spec.policies[phase.policy].generation_profile,
            )
            _validate_policy_output(phase, output)
            span = self._next_token_span(phase, output)
            token_spans[phase.id] = span
            artifacts[f"{phase.id}.tokens"] = Artifact(
                ref=f"{phase.id}.tokens",
                type=ArtifactType.TOKEN_SPAN,
                visibility=Visibility.TRAIN_ONLY,
                value=span,
                produced_by=phase.id,
            )
            artifacts[f"{phase.id}.completion_text"] = Artifact(
                ref=f"{phase.id}.completion_text",
                type=ArtifactType.COMPLETION_TEXT,
                visibility=Visibility.PUBLIC,
                value=output.text,
                produced_by=phase.id,
            )
            parser = self.parsers.get(phase.parser)
            if parser is None:
                raise RuntimeError(f"unknown parser {phase.parser!r}")
            parsed = parser(output.text, phase.output_schema)
            if not parsed.ok:
                status = phase.on_parse_error
                phase_statuses[phase.id] = status
                return (
                    PhaseExecutionRecord(
                        id=phase.id,
                        kind=PhaseKind.POLICY_CALL,
                        policy=phase.policy,
                        status=status,
                        input_refs=input_refs,
                        output_refs=tuple(ref for ref in artifacts if ref.startswith(f"{phase.id}.")),
                        token_span=span,
                        prompt_token_ids=output.prompt_token_ids,
                        completion_token_ids=output.completion_token_ids,
                        train_trace=output.train_trace,
                        next_phase=phase.next if status is PhaseStatus.REJECTED else None,
                        error=parsed.error,
                    ),
                    phase.next if status is PhaseStatus.REJECTED else None,
                )
            _validate_parser_artifacts(phase, parsed.artifacts)
            for name, value in parsed.artifacts.items():
                artifacts[f"{phase.id}.{name}"] = Artifact(
                    ref=f"{phase.id}.{name}",
                    type=_artifact_type(phase.output_schema[name]),
                    visibility=Visibility.PUBLIC,
                    value=value,
                    produced_by=phase.id,
                )
            phase_statuses[phase.id] = PhaseStatus.COMPLETED
            return (
                PhaseExecutionRecord(
                    id=phase.id,
                    kind=PhaseKind.POLICY_CALL,
                    policy=phase.policy,
                    status=PhaseStatus.COMPLETED,
                    input_refs=input_refs,
                    output_refs=tuple(ref for ref in artifacts if ref.startswith(f"{phase.id}.")),
                    token_span=span,
                    prompt_token_ids=output.prompt_token_ids,
                    completion_token_ids=output.completion_token_ids,
                    train_trace=output.train_trace,
                    next_phase=phase.next,
                ),
                phase.next,
            )
        except Exception as exc:
            phase_statuses[phase.id] = PhaseStatus.ERROR
            return (
                PhaseExecutionRecord(
                    id=phase.id,
                    kind=PhaseKind.POLICY_CALL,
                    policy=phase.policy,
                    status=PhaseStatus.ERROR,
                    input_refs=input_refs,
                    output_refs=(),
                    next_phase=None,
                    error=str(exc),
                ),
                None,
            )

    def _execute_verifier_phase(
        self,
        phase: VerifierPhaseSpec,
        artifacts: dict[str, Artifact],
        phase_statuses: dict[str, PhaseStatus],
        gate_reports: dict[str, GateReport],
    ) -> tuple[PhaseExecutionRecord, str | None]:
        input_refs = tuple(phase.inputs.values())
        try:
            inputs = self._resolve_inputs(input_refs, artifacts, allow_hidden=True)
            checks: list[GateCheck] = []
            for gate in phase.gates:
                gate_fn = self.gates.get(gate)
                if gate_fn is None:
                    checks.append(
                        GateCheck(
                            gate=gate,
                            backend="registry",
                            status=GateStatus.ERROR,
                            message=f"unknown gate {gate!r}",
                        )
                    )
                    continue
                checks.append(gate_fn(inputs))
            report = GateReport(phase=phase.id, checks=tuple(checks))
            status = report.aggregate_status
            gate_reports[phase.id] = report
            phase_statuses[phase.id] = status
            artifacts[f"{phase.id}.gate_report"] = Artifact(
                ref=f"{phase.id}.gate_report",
                type=ArtifactType.GATE_REPORT,
                visibility=Visibility.HIDDEN,
                value=report,
                produced_by=phase.id,
            )
            outputs = [f"{phase.id}.gate_report"]
            if phase.failure_summary is not None and status is PhaseStatus.REJECTED:
                artifacts[f"{phase.id}.failure_summary"] = Artifact(
                    ref=f"{phase.id}.failure_summary",
                    type=ArtifactType.FAILURE_SUMMARY,
                    visibility=Visibility.SANITIZED,
                    value=self._failure_summary(report),
                    produced_by=phase.id,
                )
                outputs.append(f"{phase.id}.failure_summary")
            return (
                PhaseExecutionRecord(
                    id=phase.id,
                    kind=PhaseKind.VERIFIER,
                    policy=None,
                    status=status,
                    input_refs=input_refs,
                    output_refs=tuple(outputs),
                    gate_report_ref=f"{phase.id}.gate_report",
                    gate_checks=report.checks,
                    next_phase=phase.on[status],
                ),
                phase.on[status],
            )
        except Exception as exc:
            phase_statuses[phase.id] = PhaseStatus.ERROR
            return (
                PhaseExecutionRecord(
                    id=phase.id,
                    kind=PhaseKind.VERIFIER,
                    policy=None,
                    status=PhaseStatus.ERROR,
                    input_refs=input_refs,
                    output_refs=(),
                    next_phase=phase.on.get(PhaseStatus.ERROR),
                    error=str(exc),
                ),
                phase.on.get(PhaseStatus.ERROR),
            )

    def _resolve_inputs(
        self,
        refs: tuple[str, ...],
        artifacts: Mapping[str, Artifact],
        *,
        allow_hidden: bool,
    ) -> dict[str, Artifact]:
        resolved: dict[str, Artifact] = {}
        for ref in refs:
            if ref not in artifacts:
                raise RuntimeError(f"missing artifact {ref!r}")
            artifact = artifacts[ref]
            if not allow_hidden and artifact.visibility not in {Visibility.PUBLIC, Visibility.SANITIZED}:
                raise RuntimeError(f"policy prompt attempted to read {artifact.visibility.value} artifact {ref!r}")
            resolved[ref] = artifact
        return resolved

    def _render_prompt(self, template: str, inputs: Mapping[str, Artifact]) -> str:
        values = "\n".join(f"{ref}: {artifact.value}" for ref, artifact in sorted(inputs.items()))
        return f"{template}\n{values}".strip()

    def _next_token_span(self, phase: PolicyCallPhaseSpec, output: PolicyOutput) -> TokenSpan:
        count = len(output.completion_token_ids) if output.completion_token_ids else len(output.text.split())
        count = max(1, count)
        span = TokenSpan(
            policy=phase.policy,
            phase=phase.id,
            start=self._token_cursor,
            end=self._token_cursor + count,
            mask_tags=frozenset({CreditMask.PHASE_TOKENS}),
        )
        self._token_cursor += count
        return span

    def _failure_summary(self, report: GateReport) -> str:
        failed = [
            f"{check.gate}:{check.status.value}"
            for check in report.checks
            if check.status is not GateStatus.VERIFIED
        ]
        return "; ".join(failed) if failed else "no verifier failure"

    def _credit_events(
        self,
        *,
        terminal_status: TerminalStatus,
        phase_statuses: Mapping[str, PhaseStatus],
        gate_reports: Mapping[str, GateReport],
        token_spans: Mapping[str, TokenSpan],
    ) -> list[CreditEvent]:
        if terminal_status is TerminalStatus.ERROR:
            return []
        events: list[CreditEvent] = []
        for route in self.graph.spec.credit.routes:
            if not _eval_predicate(route.when, phase_statuses, gate_reports):
                continue
            span = token_spans.get(route.target.phase)
            if route.target.mask is not CreditMask.NONE and span is None:
                continue
            events.append(
                CreditEvent(
                    route=route.id,
                    value=route.reward.value,
                    policy=route.target.policy,
                    phase=route.target.phase,
                    mask=route.target.mask,
                    token_span=span if route.target.mask is not CreditMask.NONE else None,
                )
            )
        return events

    def _error_record(self, phase_id: str, error: str) -> PhaseExecutionRecord:
        return PhaseExecutionRecord(
            id=phase_id,
            kind=PhaseKind.TERMINATE,
            policy=None,
            status=PhaseStatus.ERROR,
            input_refs=(),
            output_refs=(),
            error=error,
        )


def math_answer_parser(text: str, output_schema: Mapping[str, str]) -> ParseResult:
    answer = _extract_answer(text)
    if answer is None:
        return ParseResult(ok=False, artifacts={}, error="no answer found")
    return ParseResult(ok=True, artifacts=_answer_artifacts(answer, output_schema))


def record_answer_parser(record_format: RecordFormatConfig) -> ParserFn:
    """The strict parser of a think_boxed policy (Spec 02 §3.4).

    The answer is the content of the LAST balanced answer wrapper
    (``record_format.answer_wrapper``, ``\\boxed{}`` by default; nested braces
    counted, ``core.record_format.last_boxed_content``). No closed wrapper is
    the ``no_answer`` parse failure; there is no prose fallback, because a
    record-format model states its answer in the wrapper and nowhere else.
    """
    opener = record_format.answer_wrapper[:-1]

    def parse(text: str, output_schema: Mapping[str, str]) -> ParseResult:
        answer = last_boxed_content(text, opener)
        if answer is None or not answer.strip():
            return ParseResult(ok=False, artifacts={}, error="no_answer")
        return ParseResult(ok=True, artifacts=_answer_artifacts(_clean_answer_candidate(answer), output_schema))

    return parse


def tool_record_parser(record_format: RecordFormatConfig) -> ParserFn:
    """The parser of a policy that answers in a tool record or a DSL record
    (Spec 03 §3.1; ``rl.answers.read_answer``): the response of a Python call,
    the program of a Lean call, a ``\\boxed{}`` after the last response block
    (an observe-then-answer record), or the box of a DSL record. The answer
    artifact is a ``PolicyAnswer`` (``str()`` is its text); the error is a
    ``tool_eval.PARSE_FAIL_CODES`` name."""
    fmt = reader_format(record_format)

    def parse(text: str, output_schema: Mapping[str, str]) -> ParseResult:
        answer = read_answer(text, fmt)
        if isinstance(answer, AnswerParseFailure):
            return ParseResult(ok=False, artifacts={}, error=answer.code)
        return ParseResult(ok=True, artifacts=_answer_artifacts(answer, output_schema))

    return parse


def _answer_artifacts(answer: object, output_schema: Mapping[str, str]) -> dict[str, object]:
    artifacts: dict[str, object] = {}
    for name, type_name in output_schema.items():
        clean_type = type_name.removesuffix("?")
        if clean_type == "completion_text":
            continue
        if clean_type == "answer":
            artifacts[name] = answer
    return artifacts


_LOW_INFORMATION_REFLECTIONS = frozenset(
    {
        "try again",
        "try again.",
        "i will try again",
        "i should try again",
        "check again",
        "recompute",
        "recompute.",
        "fix it",
        "fix the answer",
        "the first answer was wrong",
        "the answer was wrong",
    }
)


def plain_text_nonempty_parser(text: str, output_schema: Mapping[str, str]) -> ParseResult:
    if not text.strip():
        return ParseResult(ok=False, artifacts={}, error="empty text")
    artifacts: dict[str, object] = {}
    for name, type_name in output_schema.items():
        if type_name.removesuffix("?") in {"completion_text", "reflection_text"}:
            continue
        artifacts[name] = text.strip()
    return ParseResult(ok=True, artifacts=artifacts)


def reflection_text_parser(text: str, output_schema: Mapping[str, str]) -> ParseResult:
    reflection = _clean_reflection_text(text)
    if reflection is None:
        return ParseResult(ok=False, artifacts={}, error="low-information reflection")
    artifacts: dict[str, object] = {}
    for name, type_name in output_schema.items():
        if type_name.removesuffix("?") in {"completion_text", "reflection_text"}:
            continue
        artifacts[name] = reflection
    return ParseResult(ok=True, artifacts=artifacts)


def answer_exact_gate(inputs: Mapping[str, Artifact]) -> GateCheck:
    answer = _find_candidate_answer(inputs)
    task = _find_task(inputs)
    if answer is None or task is None:
        return GateCheck(
            gate="answer_exact",
            backend="python",
            status=GateStatus.ERROR,
            message="answer_exact requires a public policy answer and task artifacts",
        )
    if task.answer_key is not None:
        judgement = judge(answer, task.answer_key, _find_tool_observation(inputs))
        return GateCheck(
            gate="answer_exact",
            backend="typed_comparator",
            status=_GATE_OF_JUDGEMENT.get(judgement.status, GateStatus.REFUTED),
            message=f"candidate answer judged against the hidden answer key: {judgement.status.value}",
        )
    if isinstance(answer, PolicyAnswer) and answer.source is not AnswerSource.BOXED:
        return GateCheck(
            gate="answer_exact",
            backend="python",
            status=GateStatus.ERROR,
            message="a tool-record answer needs the task's answer key (its answer type)",
        )
    status = (
        GateStatus.VERIFIED
        if normalize_answer(str(answer)) == normalize_answer(str(task.answer))
        else GateStatus.REFUTED
    )
    return GateCheck(
        gate="answer_exact",
        backend="python",
        status=status,
        message="candidate answer checked against hidden task answer",
    )


# A judgement that is not ``equal`` refutes, except one that needed a tool run
# that did not happen: that is not the policy's failure (a tool that did not
# run is never a rejection, tool_records/CLAUDE.md).
_GATE_OF_JUDGEMENT = {
    JudgementStatus.EQUAL: GateStatus.VERIFIED,
    JudgementStatus.UNAVAILABLE: GateStatus.UNAVAILABLE,
}


def default_parsers(record_format: RecordFormatConfig | None = None) -> dict[str, ParserFn]:
    """The registered parsers. ``record_answer_v1`` is the strict wrapper
    parser of ``record_format`` (the default config's ``\\boxed{}`` when None);
    a graph selects it by name for a think_boxed policy. ``tool_record_v1``
    reads tool records too (``tool_record_parser``), with the same strings."""
    return {
        "math_answer_v1": math_answer_parser,
        "math_answer_or_actions_v1": math_answer_parser,
        "record_answer_v1": record_answer_parser(record_format or RecordFormatConfig()),
        "tool_record_v1": tool_record_parser(record_format or RecordFormatConfig()),
        "plain_text_nonempty_v1": plain_text_nonempty_parser,
        "reflection_text_v1": reflection_text_parser,
    }


def default_gates() -> dict[str, GateFn]:
    return {"answer_exact": answer_exact_gate}


def _extract_answer(text: str) -> str | None:
    stripped = text.strip()
    if not stripped:
        return None
    explicit = _extract_explicit_answer(stripped)
    if explicit is not None:
        return explicit
    if "\n" in stripped:
        last_line = stripped.splitlines()[-1].strip()
        explicit = _extract_explicit_answer(last_line)
        if explicit is not None:
            return explicit
    if _looks_like_bare_answer(stripped):
        return _clean_answer_candidate(stripped)
    return None


_BOXED_SPACE = re.compile(r"\\boxed\s+\{")


def _extract_explicit_answer(text: str) -> str | None:
    # The last balanced \boxed{...} (nested braces counted), the one scanner
    # the formatter, the grader and the weighter use (core/record_format.py).
    # LaTeX allows space before the group (`\boxed {5}`); this lenient
    # prose parser folds it so the scanner sees the canonical opener.
    boxed = last_boxed_content(_BOXED_SPACE.sub(r"\\boxed{", text))
    if boxed is not None and boxed.strip():
        return _clean_answer_candidate(boxed)
    number = r"[+-]?(?:\d[\d,]*(?:\.\d+)?|\d*\.\d+)(?:\s*/\s*[+-]?\d[\d,]*)?"
    markers = (
        rf"(?:final\s+answer|answer|ans)\s*(?:is|=|:)\s*({number})",
        rf"(?:therefore|so)\s+({number})\s*$",
    )
    for pattern in markers:
        matches = re.findall(pattern, text, flags=re.IGNORECASE)
        if matches:
            return _clean_answer_candidate(matches[-1])
    token_markers = re.findall(
        r"(?:final\s+answer|answer|ans)\s*(?:is|=|:)\s*([^\s\n.;]+)",
        text,
        flags=re.IGNORECASE,
    )
    if token_markers:
        return _clean_answer_candidate(token_markers[-1])
    return None


def _clean_answer_candidate(value: str) -> str:
    return value.strip().strip("$").strip().rstrip(",").strip()


def _looks_like_bare_answer(value: str) -> bool:
    if len(value.split()) > 6:
        return False
    return bool(
        re.fullmatch(
            r"[+-]?(?:\d[\d,]*(?:\.\d+)?|\d*\.\d+)(?:\s*/\s*[+-]?\d[\d,]*)?",
            value.strip().strip("$"),
        )
    )


def _clean_reflection_text(text: str) -> str | None:
    stripped = " ".join(text.strip().split())
    if not stripped:
        return None
    normalized = stripped.casefold().strip()
    if normalized in _LOW_INFORMATION_REFLECTIONS:
        return None
    words = re.findall(r"[A-Za-z0-9_+*/=<>-]+", stripped)
    if len(words) < 4:
        return None
    return stripped


def _find_artifact_value(inputs: Mapping[str, Artifact], *, suffix: str) -> object | None:
    for ref, artifact in inputs.items():
        if ref.endswith(suffix):
            return artifact.value
    return None


def _find_candidate_answer(inputs: Mapping[str, Artifact]) -> object | None:
    for ref, artifact in inputs.items():
        if ref == "source.answer":
            continue
        if not ref.endswith(".answer"):
            continue
        if artifact.visibility not in {Visibility.PUBLIC, Visibility.SANITIZED}:
            continue
        return artifact.value
    return None


def _find_tool_observation(inputs: Mapping[str, Artifact]) -> ToolObservation | None:
    """The tool's run of the policy's program, when a phase supplied one
    (a Lean answer cannot be judged without it)."""
    found = [artifact.value for artifact in inputs.values() if isinstance(artifact.value, ToolObservation)]
    if len(found) > 1:
        raise RuntimeError("answer_exact received more than one tool observation")
    return found[0] if found else None


def _find_task(inputs: Mapping[str, Artifact]) -> RolloutTask | None:
    for artifact in inputs.values():
        if isinstance(artifact.value, RolloutTask):
            return artifact.value
    return None


def _artifact_type(type_name: str) -> ArtifactType:
    return ArtifactType(type_name.removesuffix("?"))


def _validate_policy_output(phase: PolicyCallPhaseSpec, output: PolicyOutput) -> None:
    if output.completion_token_ids:
        count = len(output.completion_token_ids)
    else:
        count = len(output.text.split())
    if count > phase.max_tokens:
        raise RuntimeError(
            f"policy output for phase {phase.id!r} has {count} completion tokens, "
            f"exceeding max_tokens={phase.max_tokens}"
        )


def _validate_parser_artifacts(
    phase: PolicyCallPhaseSpec,
    artifacts: Mapping[str, object],
) -> None:
    declared = set(phase.output_schema)
    emitted = set(artifacts)
    extra = sorted(emitted.difference(declared))
    if extra:
        raise RuntimeError(f"parser for phase {phase.id!r} emitted undeclared artifact(s): {extra}")

    missing: list[str] = []
    for name, type_name in phase.output_schema.items():
        clean_type = type_name.removesuffix("?")
        if name == "completion_text" or clean_type in {"completion_text", "reflection_text"}:
            continue
        if type_name.endswith("?"):
            continue
        if name not in artifacts:
            missing.append(name)
    if missing:
        raise RuntimeError(f"parser for phase {phase.id!r} omitted required artifact(s): {missing}")


def _eval_predicate(predicate, phase_statuses, gate_reports) -> bool:
    from olympiad_data.rl.schema import (
        AllPredicate,
        AnyPredicate,
        GateStatusPredicate,
        NotPredicate,
        PhaseStatusPredicate,
    )

    if isinstance(predicate, AllPredicate):
        return all(_eval_predicate(term, phase_statuses, gate_reports) for term in predicate.terms)
    if isinstance(predicate, AnyPredicate):
        return any(_eval_predicate(term, phase_statuses, gate_reports) for term in predicate.terms)
    if isinstance(predicate, NotPredicate):
        return not _eval_predicate(predicate.term, phase_statuses, gate_reports)
    if isinstance(predicate, PhaseStatusPredicate):
        return phase_statuses.get(predicate.phase) is predicate.status
    if isinstance(predicate, GateStatusPredicate):
        report = gate_reports.get(predicate.phase)
        if report is None:
            return False
        return any(
            check.gate == predicate.gate and check.status is predicate.status
            for check in report.checks
        )
    return False
