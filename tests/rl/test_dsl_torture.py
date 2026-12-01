from __future__ import annotations

import math
import random
import string
from collections.abc import Callable, Mapping
from dataclasses import replace

import pytest
import torch
import yaml

import olympiad_data.rl  # noqa: F401 - imports standard rollout registrations
from olympiad_data.rl.compiler import RolloutGraphCompiler
from olympiad_data.rl.dsl import build_rollout_graph
from olympiad_data.rl.loss import build_grpo_rollout_batch
from olympiad_data.rl.rollout import (
    ParseResult,
    PolicyOutput,
    RolloutExecutor,
    RolloutTask,
    ScriptedPolicyRuntime,
    default_gates,
    default_parsers,
)
from olympiad_data.rl.run_config import load_rl_run_config
from olympiad_data.rl.schema import (
    AllPredicate,
    Artifact,
    ArtifactExistsPredicate,
    CreditEvent,
    CreditMask,
    CreditRouteSpec,
    CreditSpec,
    CreditTargetSpec,
    FailureSummarySpec,
    GateCheck,
    GateStatus,
    GateStatusPredicate,
    NotPredicate,
    PhaseExecutionRecord,
    PhaseKind,
    PhaseStatus,
    PhaseStatusPredicate,
    PolicyCallPhaseSpec,
    PolicyKind,
    PolicyRoleSpec,
    RewardSpec,
    RolloutGraphSpec,
    RolloutRecord,
    SourceProvenance,
    TerminalStatus,
    TerminatePhaseSpec,
    TokenSpan,
    ValidationError,
    VerifierPhaseSpec,
    Visibility,
)
from olympiad_data.rl.security import stable_json_dumps
from olympiad_data.rl.selection import load_rl_selection
from olympiad_data.rl.telemetry import extract_events
from olympiad_data.rl.trainer import (
    RLTrainingConfig,
    compute_selected_token_logprobs,
    run_rl_optimizer_step,
)


def _graph_spec(name: str = "reflect_retry_reward_v1") -> RolloutGraphSpec:
    return build_rollout_graph(
        name,
        registered_gates=frozenset(default_gates()),
        registered_parsers=frozenset(default_parsers()),
    ).spec


def _compiler(
    *,
    gates: frozenset[str] | None = None,
    parsers: frozenset[str] | None = None,
) -> RolloutGraphCompiler:
    return RolloutGraphCompiler(
        registered_gates=frozenset(default_gates()) if gates is None else gates,
        registered_parsers=frozenset(default_parsers()) if parsers is None else parsers,
    )


def _compile(spec: RolloutGraphSpec, **kwargs):
    return _compiler(**kwargs).compile(spec)


def _with_phase(spec: RolloutGraphSpec, phase_id: str, phase) -> RolloutGraphSpec:
    phases = dict(spec.phases)
    phases[phase_id] = phase
    return replace(spec, phases=phases)


def _with_policy(spec: RolloutGraphSpec, policy_id: str, policy) -> RolloutGraphSpec:
    policies = dict(spec.policies)
    policies[policy_id] = policy
    return replace(spec, policies=policies)


def _with_credit_route(spec: RolloutGraphSpec, route: CreditRouteSpec) -> RolloutGraphSpec:
    return replace(spec, credit=replace(spec.credit, routes=(route,)))


def _phase(spec: RolloutGraphSpec, phase_id: str):
    return spec.phases[phase_id]


def _route(spec: RolloutGraphSpec) -> CreditRouteSpec:
    return spec.credit.routes[0]


def _deep_predicate(depth: int):
    predicate = PhaseStatusPredicate("grade_1", PhaseStatus.VERIFIED)
    for _ in range(depth):
        predicate = NotPredicate(predicate)
    return predicate


def _compile_case_params():
    def bad_policy_id(spec):
        policy = replace(spec.policies["solver"], id="Solver-Bad")
        return replace(spec, policies={"Solver-Bad": policy})

    def bad_phase_id(spec):
        phase = replace(_phase(spec, "attempt_1"), id="Attempt-1")
        phases = dict(spec.phases)
        phases.pop("attempt_1")
        phases["Attempt-1"] = phase
        return replace(spec, start="Attempt-1", phases=phases)

    def bad_credit_id(spec):
        return _with_credit_route(spec, replace(_route(spec), id="bad-route"))

    def unknown_policy(spec):
        return _with_phase(spec, "attempt_1", replace(_phase(spec, "attempt_1"), policy="ghost"))

    def external_update(spec):
        return _with_policy(
            spec,
            "solver",
            replace(spec.policies["solver"], kind=PolicyKind.EXTERNAL, update=True),
        )

    def shares_unknown(spec):
        return _with_policy(spec, "reflector", replace(spec.policies["reflector"], shares_weights_with="ghost"))

    def shares_external(spec):
        policies = dict(spec.policies)
        policies["judge"] = PolicyRoleSpec(
            id="judge",
            kind=PolicyKind.EXTERNAL,
            model_ref=None,
            update=False,
        )
        policies["reflector"] = replace(policies["reflector"], shares_weights_with="judge")
        return replace(spec, policies=policies)

    def missing_start(spec):
        return replace(spec, start="missing")

    def start_verifier(spec):
        return replace(spec, start="grade_1")

    def start_terminal(spec):
        return replace(spec, start="stop_failure")

    def max_tokens_zero(spec):
        return _with_phase(spec, "attempt_1", replace(_phase(spec, "attempt_1"), max_tokens=0))

    def unknown_parser(spec):
        return _with_phase(spec, "attempt_1", replace(_phase(spec, "attempt_1"), parser="ghost_parser"))

    def bad_parse_error_status(spec):
        return _with_phase(
            spec,
            "attempt_1",
            replace(_phase(spec, "attempt_1"), on_parse_error=PhaseStatus.COMPLETED),
        )

    def missing_completion_text(spec):
        return _with_phase(
            spec,
            "attempt_1",
            replace(_phase(spec, "attempt_1"), output_schema={"answer": "answer"}),
        )

    def missing_next(spec):
        return _with_phase(spec, "attempt_1", replace(_phase(spec, "attempt_1"), next="missing"))

    def verifier_no_gates(spec):
        return _with_phase(spec, "grade_1", replace(_phase(spec, "grade_1"), gates=()))

    def verifier_answer_exact_reads_hidden_answer(spec):
        return _with_phase(
            spec,
            "grade_1",
            replace(_phase(spec, "grade_1"), inputs={"answer": "source.answer", "task": "source.task"}),
        )

    def unknown_gate(spec):
        return _with_phase(spec, "grade_1", replace(_phase(spec, "grade_1"), gates=("ghost_gate",)))

    def missing_verifier_handler(spec):
        phase = _phase(spec, "grade_1")
        handlers = dict(phase.on)
        handlers.pop(PhaseStatus.TIMEOUT)
        return _with_phase(spec, "grade_1", replace(phase, on=handlers))

    def verifier_target_missing(spec):
        phase = _phase(spec, "grade_1")
        handlers = dict(phase.on)
        handlers[PhaseStatus.REJECTED] = "missing"
        return _with_phase(spec, "grade_1", replace(phase, on=handlers))

    def hidden_failure_summary(spec):
        return _with_phase(
            spec,
            "grade_1",
            replace(
                _phase(spec, "grade_1"),
                failure_summary=FailureSummarySpec("unsafe", expose=Visibility.HIDDEN),
            ),
        )

    def cycle(spec):
        return _with_phase(spec, "attempt_1", replace(_phase(spec, "attempt_1"), next="attempt_1"))

    def unreachable_phase(spec):
        phases = dict(spec.phases)
        phases["orphan_stop"] = TerminatePhaseSpec(
            id="orphan_stop",
            kind=PhaseKind.TERMINATE,
            status=TerminalStatus.SUCCESS,
        )
        return replace(spec, phases=phases)

    def no_credit_routes(spec):
        return replace(spec, credit=replace(spec.credit, routes=()))

    def credit_unknown_policy(spec):
        return _with_credit_route(spec, replace(_route(spec), target=replace(_route(spec).target, policy="ghost")))

    def credit_nontrainable_policy(spec):
        policies = dict(spec.policies)
        policies["reflector"] = replace(policies["reflector"], update=False)
        return replace(spec, policies=policies)

    def credit_verifier_phase(spec):
        return _with_credit_route(spec, replace(_route(spec), target=replace(_route(spec).target, phase="grade_1")))

    def credit_terminal_phase(spec):
        return _with_credit_route(spec, replace(_route(spec), target=replace(_route(spec).target, phase="stop_failure")))

    def credit_policy_mismatch(spec):
        return _with_credit_route(spec, replace(_route(spec), target=replace(_route(spec).target, policy="solver")))

    def nonzero_none_mask(spec):
        return _with_credit_route(spec, replace(_route(spec), target=replace(_route(spec).target, mask=CreditMask.NONE)))

    def predicate_unknown_phase(spec):
        return _with_credit_route(spec, replace(_route(spec), when=PhaseStatusPredicate("ghost", PhaseStatus.VERIFIED)))

    def gate_predicate_nonverifier(spec):
        return _with_credit_route(
            spec,
            replace(_route(spec), when=GateStatusPredicate("attempt_1", "answer_exact", GateStatus.VERIFIED)),
        )

    def gate_predicate_missing_gate(spec):
        return _with_credit_route(
            spec,
            replace(_route(spec), when=GateStatusPredicate("grade_1", "ghost_gate", GateStatus.VERIFIED)),
        )

    def artifact_predicate_unknown_ref(spec):
        return _with_credit_route(spec, replace(_route(spec), when=ArtifactExistsPredicate("grade_1.secret")))

    def raw_string_predicate(spec):
        return _with_credit_route(spec, replace(_route(spec), when="grade_1.verified"))  # type: ignore[arg-type]

    def empty_all_predicate(spec):
        return _with_credit_route(spec, replace(_route(spec), when=AllPredicate(())))

    def deep_predicate(spec):
        return _with_credit_route(spec, replace(_route(spec), when=_deep_predicate(10)))

    def nonverifier_backed_credit(spec):
        return _with_credit_route(spec, replace(_route(spec), when=ArtifactExistsPredicate("source.problem")))

    return [
        pytest.param("bad_policy_id", bad_policy_id, r"policy id", id="graph-bad-policy-id"),
        pytest.param("bad_phase_id", bad_phase_id, r"phase id", id="graph-bad-phase-id"),
        pytest.param("bad_credit_id", bad_credit_id, r"credit route id", id="graph-bad-credit-id"),
        pytest.param("unknown_policy", unknown_policy, r"unknown policy", id="graph-unknown-policy"),
        pytest.param("external_update", external_update, r"external policy .* cannot update", id="graph-external-update"),
        pytest.param("shares_unknown", shares_unknown, r"shares weights with unknown policy", id="graph-share-unknown"),
        pytest.param("shares_external", shares_external, r"cannot share weights with external policy", id="graph-share-external"),
        pytest.param("missing_start", missing_start, r"start phase .* does not exist", id="graph-missing-start"),
        pytest.param("start_verifier", start_verifier, r"start phase .* must be a policy_call", id="graph-start-verifier"),
        pytest.param("start_terminal", start_terminal, r"start phase .* must be a policy_call", id="graph-start-terminal"),
        pytest.param("max_tokens_zero", max_tokens_zero, r"max_tokens >= 1", id="graph-zero-max-tokens"),
        pytest.param("unknown_parser", unknown_parser, r"unknown parser", id="graph-unknown-parser"),
        pytest.param("bad_parse_error_status", bad_parse_error_status, r"on_parse_error", id="graph-bad-parse-status"),
        pytest.param("missing_completion_text", missing_completion_text, r"must emit completion_text", id="graph-missing-completion"),
        pytest.param("missing_next", missing_next, r"next target .* missing", id="graph-missing-next"),
        pytest.param("verifier_no_gates", verifier_no_gates, r"requires at least one gate", id="graph-no-gates"),
        pytest.param("verifier_answer_exact_reads_hidden_answer", verifier_answer_exact_reads_hidden_answer, r"source.answer", id="graph-answer-exact-hidden"),
        pytest.param("unknown_gate", unknown_gate, r"unknown gate", id="graph-unknown-gate"),
        pytest.param("missing_verifier_handler", missing_verifier_handler, r"missing on handlers", id="graph-missing-handler"),
        pytest.param("verifier_target_missing", verifier_target_missing, r"target .* missing", id="graph-missing-verifier-target"),
        pytest.param("hidden_failure_summary", hidden_failure_summary, r"failure summaries must be sanitized", id="graph-hidden-summary"),
        pytest.param("cycle", cycle, r"cycle detected", id="graph-cycle"),
        pytest.param("unreachable_phase", unreachable_phase, r"unreachable phase", id="graph-unreachable"),
        pytest.param("no_credit_routes", no_credit_routes, r"requires at least one credit route", id="graph-no-credit"),
        pytest.param("credit_unknown_policy", credit_unknown_policy, r"targets unknown policy", id="credit-unknown-policy"),
        pytest.param("credit_nontrainable_policy", credit_nontrainable_policy, r"non-trainable policy", id="credit-nontrainable"),
        pytest.param("credit_verifier_phase", credit_verifier_phase, r"targets non-policy phase", id="credit-verifier-phase"),
        pytest.param("credit_terminal_phase", credit_terminal_phase, r"targets non-policy phase", id="credit-terminal-phase"),
        pytest.param("credit_policy_mismatch", credit_policy_mismatch, r"but phase .* uses", id="credit-policy-mismatch"),
        pytest.param("nonzero_none_mask", nonzero_none_mask, r"nonzero reward with none mask", id="credit-none-mask"),
        pytest.param("predicate_unknown_phase", predicate_unknown_phase, r"unknown phase", id="predicate-unknown-phase"),
        pytest.param("gate_predicate_nonverifier", gate_predicate_nonverifier, r"non-verifier phase", id="predicate-nonverifier"),
        pytest.param("gate_predicate_missing_gate", gate_predicate_missing_gate, r"not emitted", id="predicate-missing-gate"),
        pytest.param("artifact_predicate_unknown_ref", artifact_predicate_unknown_ref, r"unknown artifact ref", id="predicate-unknown-artifact"),
        pytest.param("raw_string_predicate", raw_string_predicate, r"unsupported predicate", id="predicate-raw-string"),
        pytest.param("empty_all_predicate", empty_all_predicate, r"at least one term", id="predicate-empty-all"),
        pytest.param("deep_predicate", deep_predicate, r"nesting exceeds", id="predicate-too-deep"),
        pytest.param("nonverifier_backed_credit", nonverifier_backed_credit, r"verifier predicate", id="credit-not-verifier-backed"),
    ]


@pytest.mark.parametrize("name,mutate,match", _compile_case_params())
def test_graph_shape_and_credit_compile_torture_cases(name, mutate, match):
    del name
    with pytest.raises(ValidationError, match=match):
        _compile(mutate(_graph_spec()))


class MaliciousRuntime:
    def __init__(self, output: PolicyOutput | None = None, *, error: Exception | None = None):
        self.output = output
        self.error = error

    def generate(self, *, phase_id, policy_id, prompt, max_tokens, generation_profile=None):
        del phase_id, policy_id, prompt, max_tokens, generation_profile
        if self.error is not None:
            raise self.error
        assert self.output is not None
        return self.output


def _direct_graph_with_policy_phase(*, registered_parsers: frozenset[str] | None = None, **updates):
    spec = _graph_spec("direct_answer_reward_v1")
    answer = _phase(spec, "answer")
    assert isinstance(answer, PolicyCallPhaseSpec)
    return _compile(
        _with_phase(spec, "answer", replace(answer, **updates)),
        parsers=registered_parsers,
    )


def _direct_graph_with_gate_ids(gates: tuple[str, ...], *, registered: frozenset[str] | None = None):
    spec = _graph_spec("direct_answer_reward_v1")
    grade = _phase(spec, "grade")
    assert isinstance(grade, VerifierPhaseSpec)
    return _compile(_with_phase(spec, "grade", replace(grade, gates=gates)), gates=registered)


def _task(answer: str = "42") -> RolloutTask:
    return RolloutTask(
        recipe_id="rl.torture",
        problem="What is 40 + 2?",
        answer=answer,
        stage_id="5.1.1",
        problem_type="fixture",
        seed=99,
    )


def _execute(graph, *, runtime, parsers=None, gates=None, answer: str = "42"):
    return RolloutExecutor(
        graph,
        policy_runtime=runtime,
        parsers=default_parsers() | (parsers or {}),
        gates=default_gates() | (gates or {}),
    ).execute(_task(answer=answer))


def _runtime_case_params():
    def parser_extra():
        graph = _direct_graph_with_policy_phase(
            parser="extra_parser",
            registered_parsers=frozenset(default_parsers()) | {"extra_parser"},
        )

        def parser(text: str, output_schema: Mapping[str, str]) -> ParseResult:
            del text, output_schema
            return ParseResult(ok=True, artifacts={"answer": "42", "intruder": "public"})

        record = _execute(
            graph,
            runtime=ScriptedPolicyRuntime({"answer": "answer: 42"}),
            parsers={"extra_parser": parser},
        )
        phase = record.phases[0]
        assert record.terminal_status is TerminalStatus.ERROR
        assert phase.status is PhaseStatus.ERROR
        assert phase.error is not None and "undeclared artifact" in phase.error

    def parser_missing_required():
        graph = _direct_graph_with_policy_phase(
            parser="missing_parser",
            registered_parsers=frozenset(default_parsers()) | {"missing_parser"},
        )

        def parser(text: str, output_schema: Mapping[str, str]) -> ParseResult:
            del text, output_schema
            return ParseResult(ok=True, artifacts={})

        record = _execute(
            graph,
            runtime=ScriptedPolicyRuntime({"answer": "answer: 42"}),
            parsers={"missing_parser": parser},
        )
        phase = record.phases[0]
        assert record.terminal_status is TerminalStatus.ERROR
        assert phase.status is PhaseStatus.ERROR
        assert phase.error is not None and "omitted required artifact" in phase.error

    def parser_declared_optional_omitted():
        graph = _direct_graph_with_policy_phase(
            parser="optional_parser",
            output_schema={"completion_text": "completion_text", "answer": "answer?"},
            registered_parsers=frozenset(default_parsers()) | {"optional_parser"},
        )

        def parser(text: str, output_schema: Mapping[str, str]) -> ParseResult:
            del text, output_schema
            return ParseResult(ok=True, artifacts={})

        record = _execute(
            graph,
            runtime=ScriptedPolicyRuntime({"answer": "answer: 41"}),
            parsers={"optional_parser": parser},
        )
        assert record.phases[0].status is PhaseStatus.COMPLETED
        assert record.terminal_status is TerminalStatus.ERROR
        assert record.phases[1].error is not None and "missing artifact" in record.phases[1].error

    def gate_raises():
        graph = _direct_graph_with_gate_ids(("exploding_gate",), registered=frozenset(default_gates()) | {"exploding_gate"})

        def gate(inputs: Mapping[str, Artifact]) -> GateCheck:
            del inputs
            raise RuntimeError("gate exploded without success fallback")

        record = _execute(
            graph,
            runtime=ScriptedPolicyRuntime({"answer": "answer: 42"}),
            gates={"exploding_gate": gate},
        )
        verifier = record.phases[1]
        assert record.terminal_status is TerminalStatus.ERROR
        assert verifier.status is PhaseStatus.ERROR
        assert verifier.error == "gate exploded without success fallback"

    def gate_missing_at_runtime():
        spec = _graph_spec("direct_answer_reward_v1")
        grade = _phase(spec, "grade")
        assert isinstance(grade, VerifierPhaseSpec)
        graph = RolloutGraphCompiler(
            registered_gates=None,
            registered_parsers=frozenset(default_parsers()),
        ).compile(_with_phase(spec, "grade", replace(grade, gates=("missing_runtime_gate",))))
        record = _execute(graph, runtime=ScriptedPolicyRuntime({"answer": "answer: 42"}))
        verifier = record.phases[1]
        assert record.terminal_status is TerminalStatus.ERROR
        assert verifier.status is PhaseStatus.ERROR
        assert verifier.gate_checks[0].status is GateStatus.ERROR
        assert "unknown gate" in verifier.gate_checks[0].message

    def gate_unknown_status_routes_unknown_terminal():
        graph = _direct_graph_with_gate_ids(("unknown_gate",), registered=frozenset(default_gates()) | {"unknown_gate"})

        def gate(inputs: Mapping[str, Artifact]) -> GateCheck:
            del inputs
            return GateCheck(gate="unknown_gate", backend="fixture", status=GateStatus.UNKNOWN, message="bounded unknown")

        record = _execute(
            graph,
            runtime=ScriptedPolicyRuntime({"answer": "answer: 42"}),
            gates={"unknown_gate": gate},
        )
        assert record.terminal_status is TerminalStatus.UNKNOWN
        assert record.phases[1].status is PhaseStatus.UNKNOWN

    def gate_timeout_routes_timeout_terminal():
        graph = _direct_graph_with_gate_ids(("timeout_gate",), registered=frozenset(default_gates()) | {"timeout_gate"})

        def gate(inputs: Mapping[str, Artifact]) -> GateCheck:
            del inputs
            return GateCheck(gate="timeout_gate", backend="fixture", status=GateStatus.TIMEOUT, message="timeout")

        record = _execute(
            graph,
            runtime=ScriptedPolicyRuntime({"answer": "answer: 42"}),
            gates={"timeout_gate": gate},
        )
        assert record.terminal_status is TerminalStatus.TIMEOUT
        assert record.phases[1].status is PhaseStatus.TIMEOUT

    def gate_conflicting_statuses_rejects():
        gate_ids = ("verified_gate", "refuted_gate")
        graph = _direct_graph_with_gate_ids(gate_ids, registered=frozenset(default_gates()) | set(gate_ids))

        def verified(inputs: Mapping[str, Artifact]) -> GateCheck:
            del inputs
            return GateCheck(gate="verified_gate", backend="fixture", status=GateStatus.VERIFIED, message="verified")

        def refuted(inputs: Mapping[str, Artifact]) -> GateCheck:
            del inputs
            return GateCheck(gate="refuted_gate", backend="fixture", status=GateStatus.REFUTED, message="refuted")

        record = _execute(
            graph,
            runtime=ScriptedPolicyRuntime({"answer": "answer: 42"}),
            gates={"verified_gate": verified, "refuted_gate": refuted},
        )
        assert record.terminal_status is TerminalStatus.FAILED
        assert record.phases[1].status is PhaseStatus.REJECTED

    def empty_runtime_text_rejects_parse_and_never_succeeds():
        graph = _compile(_graph_spec("direct_answer_reward_v1"))
        record = _execute(graph, runtime=ScriptedPolicyRuntime({"answer": ""}))
        assert record.terminal_status is TerminalStatus.ERROR
        assert record.phases[0].status is PhaseStatus.REJECTED
        assert record.phases[0].error == "no answer found"

    def runtime_exception_is_policy_error():
        graph = _compile(_graph_spec("direct_answer_reward_v1"))
        record = _execute(graph, runtime=MaliciousRuntime(error=RuntimeError("runtime exploded")))
        assert record.terminal_status is TerminalStatus.ERROR
        assert record.phases[0].status is PhaseStatus.ERROR
        assert record.phases[0].error == "runtime exploded"

    def runtime_token_ids_exceed_max_tokens():
        graph = _direct_graph_with_policy_phase(max_tokens=1)
        record = _execute(
            graph,
            runtime=MaliciousRuntime(PolicyOutput(text="answer: 42", completion_token_ids=(1, 2))),
        )
        assert record.terminal_status is TerminalStatus.ERROR
        assert record.phases[0].status is PhaseStatus.ERROR
        assert record.phases[0].error is not None and "exceeding max_tokens=1" in record.phases[0].error

    def reflection_not_executed_gets_no_credit():
        graph = _compile(_graph_spec())
        record = _execute(graph, runtime=ScriptedPolicyRuntime({"attempt_1": "answer: 42"}))
        assert record.terminal_status is TerminalStatus.NO_UPDATE
        assert [phase.id for phase in record.phases] == ["attempt_1", "grade_1", "stop_success_no_update"]
        assert record.credit_events == ()

    def failed_retry_gets_no_credit():
        graph = _compile(_graph_spec())
        record = _execute(
            graph,
            runtime=ScriptedPolicyRuntime(
                {
                    "attempt_1": "answer: 41",
                    "reflect": "retry without seeing the hidden answer",
                    "attempt_2": "answer: 40",
                }
            ),
        )
        assert record.terminal_status is TerminalStatus.FAILED
        assert record.credit_events == ()

    return [
        pytest.param("parser_extra", parser_extra, id="runtime-parser-extra-artifact"),
        pytest.param("parser_missing_required", parser_missing_required, id="runtime-parser-missing-required"),
        pytest.param("parser_declared_optional_omitted", parser_declared_optional_omitted, id="runtime-parser-optional-omitted"),
        pytest.param("gate_raises", gate_raises, id="runtime-gate-raises"),
        pytest.param("gate_missing_at_runtime", gate_missing_at_runtime, id="runtime-gate-missing"),
        pytest.param("gate_unknown_status_routes_unknown_terminal", gate_unknown_status_routes_unknown_terminal, id="runtime-gate-unknown"),
        pytest.param("gate_timeout_routes_timeout_terminal", gate_timeout_routes_timeout_terminal, id="runtime-gate-timeout"),
        pytest.param("gate_conflicting_statuses_rejects", gate_conflicting_statuses_rejects, id="runtime-gate-conflict"),
        pytest.param("empty_runtime_text_rejects_parse_and_never_succeeds", empty_runtime_text_rejects_parse_and_never_succeeds, id="runtime-empty-text"),
        pytest.param("runtime_exception_is_policy_error", runtime_exception_is_policy_error, id="runtime-exception"),
        pytest.param("runtime_token_ids_exceed_max_tokens", runtime_token_ids_exceed_max_tokens, id="runtime-token-overflow"),
        pytest.param("reflection_not_executed_gets_no_credit", reflection_not_executed_gets_no_credit, id="credit-reflect-not-executed"),
        pytest.param("failed_retry_gets_no_credit", failed_retry_gets_no_credit, id="credit-failed-terminal-no-credit"),
    ]


@pytest.mark.parametrize("name,case", _runtime_case_params())
def test_parser_gate_runtime_and_credit_torture_cases(name, case):
    del name
    case()


def _selection_data() -> dict:
    return {
        "schema_version": 1,
        "name": "fixture_rl",
        "rollout": {"id": "reflect_retry_reward_v1"},
        "loss": {"id": "grpo_reflection_credit_v1"},
        "telemetry": {"id": "basic_rollout_health_v1"},
        "source": {
            "kind": "stage_bundle",
            "sample_stages": ["5.1.1"],
            "eval_stages": ["5.1.1"],
            "difficulty": 1.0,
            "seed": 7,
            "require_certification": False,
        },
    }


def _write_yaml(tmp_path, data):
    path = tmp_path / f"case_{len(list(tmp_path.iterdir()))}.yaml"
    path.write_text(yaml.safe_dump(data), encoding="utf-8")
    return path


@pytest.mark.parametrize(
    "section,key,value",
    [
        ("rollout", "python", "os.system"),
        ("rollout", "import", "evil.module"),
        ("rollout", "module", "evil.module"),
        ("rollout", "callback", "evil.fn"),
        ("rollout", "shell", "rm -rf /"),
        ("rollout", "command", "curl attacker"),
        ("source", "gates", ["answer_exact"]),
        ("source", "parser", "math_answer_v1"),
        ("source", "prompt_template", "leak {source.answer}"),
        ("source", "artifact_visibility", {"source.answer": "public"}),
    ],
)
def test_selection_yaml_rejects_executable_behavior_keys(tmp_path, section, key, value):
    data = _selection_data()
    data[section][key] = value

    with pytest.raises(ValueError, match="behavior keys"):
        load_rl_selection(_write_yaml(tmp_path, data))


@pytest.mark.parametrize(
    "mutate,match",
    [
        (lambda data: data.__setitem__("extra", True), r"unknown keys"),
        (lambda data: data["rollout"].__setitem__("id", "missing_rollout"), r"unknown rollout id"),
        (lambda data: data["loss"].__setitem__("id", "missing_loss"), r"unknown loss id"),
        (lambda data: data["telemetry"].__setitem__("id", "missing_telemetry"), r"unknown telemetry id"),
        (lambda data: data["source"].__setitem__("sample_stages", ["bad.stage"]), r"Invalid stage_id"),
        (lambda data: data["source"].__setitem__("eval_stages", []), r"source.eval_stages"),
        (lambda data: data["source"].__setitem__("difficulty", 1.5), r"source.difficulty"),
        (lambda data: data["source"].__setitem__("max_retries", 0), r"source.max_retries"),
        (lambda data: data["source"].__setitem__("bundle", "stage5"), r"unknown keys"),
        (lambda data: data["source"].__setitem__("bundle_ref", "stage5"), r"unknown keys"),
    ],
)
def test_selection_yaml_rejects_invalid_refs_and_shapes(tmp_path, mutate, match):
    data = _selection_data()
    mutate(data)

    with pytest.raises(ValueError, match=match):
        load_rl_selection(_write_yaml(tmp_path, data))


def _run_config_data(selection_ref: str = "reflect_retry_stage5") -> dict:
    return {
        "schema_version": 1,
        "name": "fixture_run",
        "run_id": "run-fixture",
        "selection": {"ref": selection_ref},
        "counts": {"sample": 1, "eval": 1},
        "output_root": "outputs/rl",
        "seed": 17,
        "timestamp_ms": 123,
        "telemetry": {"enabled": True},
        "curriculum": {"min_count": 1},
        "loss": {"clip_eps": 0.2},
    }


@pytest.mark.parametrize(
    "mutate,match",
    [
        (lambda data: data.__setitem__("python", "evil"), r"executable/behavior key"),
        (lambda data: data["selection"].__setitem__("parser", "math_answer_v1"), r"executable/behavior key"),
        (lambda data: data["telemetry"].__setitem__("callback", "evil.fn"), r"executable/behavior key"),
        (lambda data: data["curriculum"].__setitem__("reducers", ["ema"]), r"executable/behavior key"),
        (lambda data: data["loss"].__setitem__("lambda", "x: x"), r"executable/behavior key"),
        (lambda data: data.pop("selection"), r"missing required keys"),
        (lambda data: data.__setitem__("bundle", "fixture"), r"unknown keys"),
        (lambda data: data.__setitem__("bundle_ref", "fixture"), r"unknown keys"),
        (lambda data: data["counts"].__setitem__("sample", 0), r"counts.sample must be >= 1"),
        (lambda data: data["counts"].__setitem__("eval", True), r"counts.eval must be an integer"),
        (lambda data: data.__setitem__("output_root", ""), r"output_root must be a non-empty string"),
        (lambda data: data.__setitem__("run_id", "../escape"), r"must be a single path component"),
    ],
)
def test_run_config_yaml_rejects_executable_behavior_and_invalid_shapes(mutate, match):
    data = _run_config_data()
    mutate(data)

    with pytest.raises(ValueError, match=match):
        load_rl_run_config(data)


class TinyTokenizer:
    bos_token_id = None


class TinyPolicy(torch.nn.Module):
    def __init__(self, vocab_size: int = 16):
        super().__init__()
        self.transition_logits = torch.nn.Embedding(vocab_size, vocab_size)
        torch.nn.init.zeros_(self.transition_logits.weight)

    def forward(self, input_ids: torch.Tensor) -> dict[str, torch.Tensor]:
        return {"logits": self.transition_logits(input_ids)}


def _training_record(
    rollout_id: str,
    reward: float = 1.0,
    *,
    span: TokenSpan | None = None,
    prompt_tokens: tuple[int, ...] = (1, 2),
    completion_tokens: tuple[int, ...] = (3, 4),
    include_credit: bool = True,
) -> RolloutRecord:
    resolved_span = span or TokenSpan(policy="solver", phase="answer", start=0, end=2)
    phase = PhaseExecutionRecord(
        id="answer",
        kind=PhaseKind.POLICY_CALL,
        policy="solver",
        status=PhaseStatus.COMPLETED,
        input_refs=("source.problem",),
        output_refs=("answer.completion_text",),
        token_span=resolved_span,
        prompt_token_ids=prompt_tokens,
        completion_token_ids=completion_tokens,
        next_phase="stop_success",
    )
    credits = ()
    if include_credit:
        credits = (
            CreditEvent(
                route="direct_answer_correct",
                value=reward,
                policy="solver",
                phase="answer",
                mask=CreditMask.PHASE_TOKENS,
                token_span=resolved_span,
            ),
        )
    return RolloutRecord(
        rollout_id=rollout_id,
        recipe_id="rl.train.fixture",
        rollout_graph_id="direct",
        source_provenance=SourceProvenance(recipe_id="rl.train.fixture", stage_id="5.1.1", problem_type="fixture"),
        terminal_status=TerminalStatus.SUCCESS,
        phases=(phase,),
        credit_events=credits,
        exported_artifacts=(),
        hidden_artifact_count=1,
    )


def _valid_training_records() -> list[RolloutRecord]:
    return [
        _training_record("r1", 1.0, prompt_tokens=(1, 2), completion_tokens=(3, 4)),
        _training_record("r2", 3.0, prompt_tokens=(2, 3), completion_tokens=(4, 5)),
    ]


def _mutate_credit(record: RolloutRecord, **updates) -> RolloutRecord:
    credit = record.credit_events[0]
    return replace(record, credit_events=(replace(credit, **updates),))


@pytest.mark.parametrize(
    "bad_record,match",
    [
        (
            _mutate_credit(_training_record("bad"), value=math.nan),
            r"not finite",
        ),
        (
            _mutate_credit(_training_record("bad"), value=math.inf),
            r"not finite",
        ),
        (
            _mutate_credit(_training_record("bad"), token_span=None),
            r"has no token span",
        ),
        (
            _mutate_credit(
                _training_record("bad"),
                token_span=TokenSpan(policy="other", phase="answer", start=0, end=2),
            ),
            r"span belongs to other/answer",
        ),
        (
            _mutate_credit(
                _training_record("bad"),
                token_span=TokenSpan(policy="solver", phase="other", start=0, end=2),
            ),
            r"span belongs to solver/other",
        ),
        (
            _training_record("bad", span=TokenSpan(policy="solver", phase="answer", start=-1, end=2)),
            r"invalid token span",
        ),
        (
            _training_record("bad", span=TokenSpan(policy="solver", phase="answer", start=1, end=1)),
            r"invalid token span",
        ),
        (
            _training_record("bad", span=TokenSpan(policy="solver", phase="answer", start=3, end=2)),
            r"invalid token span",
        ),
    ],
)
def test_credit_assignment_batch_rejects_invalid_spans_and_rewards(bad_record, match):
    with pytest.raises(ValueError, match=match):
        build_grpo_rollout_batch([bad_record, _training_record("good", 2.0)], group_by=("route",), min_group_size=2)


def test_credit_assignment_batch_rejects_missing_credit_events():
    with pytest.raises(ValueError, match="without credit events"):
        build_grpo_rollout_batch([_training_record("r1", include_credit=False)], group_by=("route",), min_group_size=2)


class NoLogitsModel(torch.nn.Module):
    def __init__(self):
        super().__init__()
        self.unused = torch.nn.Parameter(torch.tensor(1.0))

    def forward(self, input_ids: torch.Tensor) -> dict[str, torch.Tensor]:
        del input_ids
        return {"hidden": torch.zeros(1)}


class RankTwoLogitsModel(torch.nn.Module):
    def __init__(self):
        super().__init__()
        self.weight = torch.nn.Parameter(torch.zeros(16, 16))

    def forward(self, input_ids: torch.Tensor) -> torch.Tensor:
        del input_ids
        return self.weight


class ShortSequenceLogitsModel(torch.nn.Module):
    def __init__(self):
        super().__init__()
        self.weight = torch.nn.Parameter(torch.zeros(1, 1, 16))

    def forward(self, input_ids: torch.Tensor) -> torch.Tensor:
        del input_ids
        return self.weight


class InfLogitsModel(torch.nn.Module):
    def __init__(self):
        super().__init__()
        self.scale = torch.nn.Parameter(torch.tensor(1.0))

    def forward(self, input_ids: torch.Tensor) -> torch.Tensor:
        return torch.full(
            (input_ids.shape[0], input_ids.shape[1], 16),
            float("inf"),
            device=input_ids.device,
        ) * self.scale


class NoParameterGradientModel(torch.nn.Module):
    def __init__(self):
        super().__init__()
        self.unused = torch.nn.Parameter(torch.tensor(1.0))

    def forward(self, input_ids: torch.Tensor) -> torch.Tensor:
        return torch.zeros(
            (input_ids.shape[0], input_ids.shape[1], 16),
            device=input_ids.device,
            requires_grad=True,
        )


def _run_training_step(records: list[RolloutRecord], *, model=None, old_logprobs=None):
    resolved_model = model or TinyPolicy()
    optimizer = torch.optim.SGD(resolved_model.parameters(), lr=0.1)
    return run_rl_optimizer_step(
        resolved_model,
        optimizer,
        records,
        tokenizer=TinyTokenizer(),
        old_logprobs=torch.zeros((2, 2)) if old_logprobs is None else old_logprobs,
        config=RLTrainingConfig(group_by=("route",), min_group_size=2),
    )


def _token_trace_case_params():
    def completion_count_mismatch():
        records = _valid_training_records()
        records[0] = replace(
            records[0],
            phases=(replace(records[0].phases[0], completion_token_ids=(3,)),),
        )
        with pytest.raises(ValueError, match="has 1 completion token ids"):
            _run_training_step(records)

    def missing_prompt_without_bos():
        records = _valid_training_records()
        records[0] = replace(records[0], phases=(replace(records[0].phases[0], prompt_token_ids=()),))
        with pytest.raises(ValueError, match="prompt token ids or bos_token_id"):
            _run_training_step(records)

    def token_id_exceeds_vocab():
        records = _valid_training_records()
        records[0] = replace(records[0], phases=(replace(records[0].phases[0], completion_token_ids=(3, 999)),))
        with pytest.raises(ValueError, match="cannot score token id 999"):
            _run_training_step(records)

    def model_forward_no_logits():
        with pytest.raises(RuntimeError, match="did not return logits"):
            _run_training_step(_valid_training_records(), model=NoLogitsModel())

    def model_logits_wrong_rank():
        with pytest.raises(RuntimeError, match="rank 2"):
            _run_training_step(_valid_training_records(), model=RankTwoLogitsModel())

    def model_logits_sequence_mismatch():
        with pytest.raises(RuntimeError, match="must match input_ids shape"):
            _run_training_step(_valid_training_records(), model=ShortSequenceLogitsModel())

    def reference_logprobs_shape_mismatch():
        with pytest.raises(ValueError, match="reference logprobs shape"):
            _run_training_step(_valid_training_records(), old_logprobs=torch.zeros((2, 1)))

    def reference_logprobs_nonfinite():
        old = torch.zeros((2, 2))
        old[0, 0] = float("inf")
        with pytest.raises(ValueError, match="reference logprobs must contain only finite values"):
            _run_training_step(_valid_training_records(), old_logprobs=old)

    def duplicate_rollout_id_rejected():
        records = _valid_training_records()
        records[1] = replace(records[1], rollout_id="r1")
        with pytest.raises(ValueError, match="duplicate rollout_id"):
            _run_training_step(records)

    def nonfinite_new_logprobs_rejected():
        with pytest.raises(ValueError, match="logprob tensors must contain only finite values"):
            _run_training_step(_valid_training_records(), model=InfLogitsModel())

    def optimizer_step_without_parameter_gradients_rejected():
        with pytest.raises(ValueError, match="produced no gradients"):
            _run_training_step(_valid_training_records(), model=NoParameterGradientModel())

    return [
        pytest.param("completion_count_mismatch", completion_count_mismatch, id="token-completion-count-mismatch"),
        pytest.param("missing_prompt_without_bos", missing_prompt_without_bos, id="token-missing-prompt-no-bos"),
        pytest.param("token_id_exceeds_vocab", token_id_exceeds_vocab, id="token-id-exceeds-vocab"),
        pytest.param("model_forward_no_logits", model_forward_no_logits, id="model-no-logits"),
        pytest.param("model_logits_wrong_rank", model_logits_wrong_rank, id="model-logits-rank"),
        pytest.param("model_logits_sequence_mismatch", model_logits_sequence_mismatch, id="model-logits-seq-mismatch"),
        pytest.param("reference_logprobs_shape_mismatch", reference_logprobs_shape_mismatch, id="old-logprobs-shape"),
        pytest.param("reference_logprobs_nonfinite", reference_logprobs_nonfinite, id="old-logprobs-nonfinite"),
        pytest.param("duplicate_rollout_id_rejected", duplicate_rollout_id_rejected, id="duplicate-rollout-id"),
        pytest.param("nonfinite_new_logprobs_rejected", nonfinite_new_logprobs_rejected, id="loss-nonfinite-new-logprobs"),
        pytest.param("optimizer_step_without_parameter_gradients_rejected", optimizer_step_without_parameter_gradients_rejected, id="optimizer-no-gradients"),
    ]


@pytest.mark.parametrize("name,case", _token_trace_case_params())
def test_token_trace_and_training_torture_cases(name, case):
    del name
    case()


def test_reference_policy_model_receives_no_gradients():
    records = _valid_training_records()
    model = TinyPolicy()
    reference = TinyPolicy()
    optimizer = torch.optim.SGD(model.parameters(), lr=0.1)

    result = run_rl_optimizer_step(
        model,
        optimizer,
        records,
        tokenizer=TinyTokenizer(),
        reference_policy_model=reference,
        config=RLTrainingConfig(group_by=("route",), min_group_size=2),
    )

    assert result.num_credited_tokens == 4
    assert result.grad_norm > 0.0
    assert all(param.grad is None for param in reference.parameters())


def test_compute_logprobs_rejects_missing_batch_record():
    records = _valid_training_records()
    batch = build_grpo_rollout_batch(records, group_by=("route",), min_group_size=2)
    with pytest.raises(ValueError, match="unknown rollout_id"):
        compute_selected_token_logprobs(TinyPolicy(), TinyTokenizer(), records[:1], batch)


def _random_hidden_answers() -> tuple[str, ...]:
    rng = random.Random(20260705)
    alphabet = string.ascii_letters + string.digits
    return tuple("SECRET_" + "".join(rng.choice(alphabet) for _ in range(18)) for _ in range(10))


@pytest.mark.parametrize("hidden_answer", _random_hidden_answers())
def test_randomized_hidden_answers_do_not_escape_exported_rollout_or_telemetry(hidden_answer):
    graph = _compile(_graph_spec("direct_answer_reward_v1"))
    record = _execute(
        graph,
        runtime=ScriptedPolicyRuntime({"answer": "answer: definitely_wrong"}),
        answer=hidden_answer,
    )

    assert hidden_answer in record.sensitive_values
    assert all(artifact.visibility in {Visibility.PUBLIC, Visibility.SANITIZED} for artifact in record.exported_artifacts)
    assert all(artifact.ref != "source.answer" for artifact in record.exported_artifacts)
    assert hidden_answer not in stable_json_dumps(record.exported_artifacts)
    events = extract_events(record, run_id="run-random-leak-check", timestamp_ms=123)
    assert hidden_answer not in stable_json_dumps([event.to_json_dict() for event in events])


def test_telemetry_rejects_phase_error_containing_hidden_answer():
    hidden_answer = "SECRET_phase_error_leak"
    record = _execute(
        _compile(_graph_spec("direct_answer_reward_v1")),
        runtime=ScriptedPolicyRuntime({"answer": "answer: wrong"}),
        answer=hidden_answer,
    )
    phase = record.phases[0]
    leaked = replace(
        record,
        phases=tuple(
            replace(phase, error=f"leaked hidden value: {hidden_answer}") if item.id == phase.id else item
            for item in record.phases
        ),
    )

    with pytest.raises(RuntimeError, match="telemetry attempted to export hidden artifact values"):
        extract_events(leaked, run_id="run-leak-check", timestamp_ms=456)
