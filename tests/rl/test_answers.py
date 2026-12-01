"""The RL answer reader (``rl.answers``) and its wiring into the ``answer_exact`` gate.

Fixtures are real admitted pool rows (``data/tool_answer_rows.json``), among
them the three the Q-MIX audit (W8) quoted as refuted by ``normalize_answer``:
``False`` for ``0``, ``41/30`` for ``1 11/30``, and the tuple
``(3/19, '<', 33/74)``.
"""

from __future__ import annotations

import json
from pathlib import Path
from types import SimpleNamespace

import pytest

import olympiad_data.rl  # noqa: F401 - imports standard rollout registrations
from olympiad_data.core.record_format import MODE_THINK_BOXED, RecordFormatConfig
from olympiad_data.rl.answers import (
    AnswerKey,
    AnswerKeyError,
    AnswerParseFailure,
    AnswerSource,
    JudgementStatus,
    LeanGold,
    PolicyAnswer,
    ToolObservation,
    judge,
    numeric_distance_signal,
    read_answer,
    reader_format,
)
from olympiad_data.rl.dsl import build_rollout_graph
from olympiad_data.rl.reward_routes import RewardRouteId, RewardSignalBundle, score_reward_route
from olympiad_data.rl.rollout import (
    RolloutExecutor,
    RolloutTask,
    ScriptedPolicyRuntime,
    answer_exact_gate,
    default_gates,
    default_parsers,
)
from olympiad_data.rl.schema import Artifact, ArtifactType, GateStatus, TerminalStatus, Visibility
from olympiad_data.training.grading import normalize_answer

ROWS = json.loads((Path(__file__).parent / "data" / "tool_answer_rows.json").read_text(encoding="utf-8"))["rows"]
PY = sorted(name for name, row in ROWS.items() if row["tool"] == "python")
LEAN = sorted(name for name, row in ROWS.items() if row["tool"] == "lean")
FMT = reader_format()
OK = ToolObservation("lean", ran=True, accepted=True, response="")


def _key(name: str) -> AnswerKey:
    return AnswerKey.from_admitted_row(ROWS[name])


def _py(text: str) -> PolicyAnswer:
    return PolicyAnswer(AnswerSource.PYTHON_RESPONSE, text, tool="python")


def _lean(body: str) -> PolicyAnswer:
    return PolicyAnswer(AnswerSource.LEAN_PROGRAM, body, tool="lean")


def _swap(body: str, old: str, new: str) -> str:
    assert body.count(old) == 1, (old, body)
    return body.replace(old, new)


# ---------------------------------------------------------------- every row equals its own answer


@pytest.mark.parametrize("name", PY)
def test_python_row_response_equals_its_dsl_answer(name):
    row = ROWS[name]
    judgement = judge(_py(row["response"]), _key(name))
    assert judgement.status is JudgementStatus.EQUAL, judgement


@pytest.mark.parametrize("name", LEAN)
def test_lean_row_program_equals_its_dsl_answer(name):
    row = ROWS[name]
    judgement = judge(_lean(row["body"]), _key(name), OK)
    assert judgement.status is JudgementStatus.EQUAL, judgement


@pytest.mark.parametrize("name", ["py_false0", "py_mixed", "py_tuple"])
def test_the_audit_rows_normalize_answer_refuted_now_verify(name):
    row = ROWS[name]
    assert normalize_answer(row["response"]) != normalize_answer(row["dsl_answer"])
    assert judge(_py(row["response"]), _key(name)).equal


@pytest.mark.parametrize("name", PY)
def test_dsl_answer_boxed_equals_itself(name):
    """A DSL record's box (the plain-string answer of ``record_answer_v1``)
    is read as a guess under the same key."""
    assert judge(ROWS[name]["dsl_answer"], _key(name)).equal


# ---------------------------------------------------------------- a different value is unequal


@pytest.mark.parametrize(
    "name, response",
    [
        ("py_false0", "True"),
        ("py_false0", "0"),  # the lane reads `0 => False`; a bare 0 is not the print
        ("py_mixed", "41/31"),
        ("py_mixed", "42/30"),  # not in lowest terms: unreadable as a rational
        ("py_mixed", "1.3666666666666667"),  # a float reached the answer
        ("py_tuple", "(3/19, '>', 33/74)"),
        ("py_tuple", "(33/74, '<', 3/19)"),
        ("py_neg", "445"),
        ("py_decimal", "4105.50"),  # the decimal's scale is its answer
        ("py_decimal", "4105.6"),
        ("py_lexpr", "Eq(-10*r - 2, υ)"),  # an equation side by side: the swap is another statement
        ("py_lexpr", "Eq(υ, -10*r + 2)"),
        ("py_realset", "Union(Interval.Lopen(-oo, 3), Interval.open(9, oo))"),
        ("py_realset", "Union(Interval.open(-oo, 3), Interval.open(8, oo))"),
    ],
)
def test_python_near_miss_is_not_equal(name, response):
    assert not judge(_py(response), _key(name)).equal


def test_python_value_in_another_form_is_refused_by_form_rule():
    """`same` holds and `same_form` does not (L95): a print that hides a step."""
    key = AnswerKey(answer="5", type="expr")
    judgement = judge(_py("log(3125)/log(5)"), key)
    assert judgement.status is JudgementStatus.UNEQUAL
    assert "form" in judgement.detail


def test_lean_hole_spelled_without_parentheses_is_still_the_value():
    row = ROWS["lean_value_paren"]
    assert judge(_lean(_swap(row["body"], "Polynomial.C (-45)", "Polynomial.C -45")), _key("lean_value_paren"), OK).equal


@pytest.mark.parametrize(
    "name, old, new",
    [
        ("lean_value_paren", "Polynomial.C (-45)", "Polynomial.C (-46)"),
        ("lean_value_diff_merged", "= {2} :=", "= {1} :="),
        ("lean_value_diff_merged", "= {2} :=", "= ({2} : Set ℕ) :="),  # the statement is not the gold's
        ("lean_value_diff_order", "x % 480 = 440", "x % 440 = 480"),  # holes in the other order
        ("lean_verdict", "!₂[-10, 1] ∉", "!₂[-10, 1] ∈"),  # the other outcome
        ("lean_pattern_pinned", "A.det = 2 ∧", "A.det = 3 ∧"),
        ("lean_pattern_pinned", "A.rank = 2 :=", "A.rank = 1 :="),
        ("lean_pattern_pinned", "A.det = 2 ∧", "A.det = (2) ∧"),  # a pinned hole is fixed text
        ("lean_claim_hole", "21609 ∣ n ^ 2", "21610 ∣ n ^ 2"),
        ("lean_claim", "6 ∣ (n + 2)", "3 ∣ (n + 2)"),
    ],
)
def test_lean_other_value_or_outcome_is_not_equal(name, old, new):
    judgement = judge(_lean(_swap(ROWS[name]["body"], old, new)), _key(name), OK)
    assert judgement.status is JudgementStatus.UNEQUAL, judgement


def test_lean_pinned_hole_is_named():
    gold = _key("lean_pattern_pinned").lean
    assert gold.pinned == frozenset({0}) and gold.segments == ()
    assert _key("lean_value_diff_order").lean.pinned == frozenset()


def test_equal_holes_and_a_parenthesized_hole_are_placed_not_pinned():
    equal = _key("lean_equal_holes").lean
    assert equal.pinned == frozenset() and len(equal.segments) == 3
    paren = _key("lean_paren_beside_parting").lean
    assert paren.pinned == frozenset() and [paren.body[s:e] for s, e, _ in paren.segments] == ["(3 / 5)"]
    body = ROWS["lean_equal_holes"]["body"]
    assert judge(_lean(_swap(body, "= (1, 1, 1)", "= (1, 2, 1)")), _key("lean_equal_holes"), OK).status is JudgementStatus.UNEQUAL
    body = ROWS["lean_paren_beside_parting"]["body"]
    assert judge(_lean(_swap(body, "< 3} (3 / 5)", "< 3} (3/5)")), _key("lean_paren_beside_parting"), OK).equal
    assert not judge(_lean(_swap(body, "< 3} (3 / 5)", "< 3} (3 / 4)")), _key("lean_paren_beside_parting"), OK).equal
    assert not judge(_lean(_swap(body, "IsGreatest", "IsLeast")), _key("lean_paren_beside_parting"), OK).equal


# ---------------------------------------------------------------- the kernel decides whether a Lean answer exists


def test_lean_answer_needs_the_kernel_run():
    body = ROWS["lean_value_paren"]["body"]
    key = _key("lean_value_paren")
    assert judge(_lean(body), key).status is JudgementStatus.UNAVAILABLE
    assert judge(_lean(body), key, ToolObservation("lean", ran=False, accepted=False)).status is JudgementStatus.UNAVAILABLE
    refused = ToolObservation("lean", ran=True, accepted=False, response="error: unsolved goals")
    assert judge(_lean(body), key, refused).status is JudgementStatus.TOOL_FAILED
    warned = ToolObservation("lean", ran=True, accepted=True, response="warning: unused variable `h1`")
    assert judge(_lean(body), key, warned).status is JudgementStatus.TOOL_FAILED


def test_dual_lane_question_names_its_tool():
    key = AnswerKey(answer="7", type="int", tool="python", tool_required=True)
    assert judge(_py("7"), key).equal
    call = PolicyAnswer(AnswerSource.BOXED, "7", tool="lean")
    assert judge(call, key).status is JudgementStatus.WRONG_TOOL
    assert judge("7", key).equal  # a DSL record calls no tool


def test_key_refuses_a_row_whose_own_answer_is_not_its_answer():
    with pytest.raises(AnswerKeyError):
        AnswerKey.from_admitted_row(dict(ROWS["py_mixed"], response="41/31"))
    with pytest.raises(AnswerKeyError):
        AnswerKey.from_admitted_row(dict(ROWS["lean_verdict"], response="warning: unused variable"))
    with pytest.raises(AnswerKeyError):
        AnswerKey(answer="1 11/31 x", type="rational")  # the answer does not read as its type
    assert AnswerKey.from_admitted_row(dict(ROWS["py_mixed"], response="41/31"), check=False).answer == "1 11/30"


def test_key_refuses_lean_spans_that_do_not_hold_the_holes():
    row = dict(ROWS["lean_value_paren"], hole="-46")
    with pytest.raises(AnswerKeyError):
        AnswerKey.from_admitted_row(row)
    with pytest.raises(AnswerKeyError):
        LeanGold(body=ROWS["lean_verdict"]["body"], spans=(), rule="verdict_diff")


# ---------------------------------------------------------------- reading a completion


def _record(name: str) -> str:
    row = ROWS[name]
    spans = row.get("answer_spans") if row["tool"] == "lean" else None
    rendered = FMT.render_tool(row["question"], row["tool"], row["body"], row["response"], answer_spans=spans)
    return rendered.text[len(row["question"]) + 1 : -len(FMT.eos_token)]


def test_read_today_python_record_reads_the_response():
    answer = read_answer(_record("py_mixed"), FMT)
    assert answer == PolicyAnswer(AnswerSource.PYTHON_RESPONSE, "41/30", tool="python", response="41/30")


def test_read_today_lean_record_reads_the_program():
    answer = read_answer(_record("lean_verdict"), FMT)
    assert answer.source is AnswerSource.LEAN_PROGRAM and answer.text == ROWS["lean_verdict"]["body"]


def test_read_observe_then_answer_reads_the_final_box():
    text = _record("py_mixed") + "\n\\boxed{1 11/30}"
    answer = read_answer(text, FMT)
    assert answer == PolicyAnswer(AnswerSource.BOXED, "1 11/30", tool="python", response="41/30")
    assert judge(answer, _key("py_mixed")).equal
    lean = read_answer(_record("lean_value_paren") + "\n\\boxed{−45}", FMT)
    assert lean.source is AnswerSource.BOXED and judge(lean, _key("lean_value_paren")).equal


def test_a_box_printed_by_the_program_is_not_the_answer():
    text = FMT.render_tool("q", "python", 'print("\\\\boxed{9}")', "\\boxed{9}").text[2 : -len(FMT.eos_token)]
    answer = read_answer(text, FMT)
    assert answer.source is AnswerSource.PYTHON_RESPONSE and answer.text == "\\boxed{9}"


def test_read_dsl_record_and_parse_failures():
    assert read_answer("<think>\nx\n</think>\n\\boxed{4}", FMT) == PolicyAnswer(AnswerSource.BOXED, "4")
    assert read_answer("the answer is 4", FMT) == AnswerParseFailure("channel_mismatch", read_answer("the answer is 4", FMT).detail)
    unclosed = _record("py_mixed").rsplit("\n", 1)[0]
    assert read_answer(unclosed, FMT).code == "no_answer"
    broken = _record("py_mixed").replace("<parameter=code>", "<parameter=src>")
    assert read_answer(broken, FMT).code == "malformed_call"
    empty = FMT.render_tool("q", "python", "print()", "").text[2 : -len(FMT.eos_token)]
    assert read_answer(empty, FMT).code == "no_answer"


def test_reader_format_reads_a_tags_mode_config_with_its_strings():
    fmt = reader_format(RecordFormatConfig())
    assert fmt.config.mode == MODE_THINK_BOXED
    assert fmt.config.response_open == "<tool_response>"


# ---------------------------------------------------------------- the gate and the executor


def _inputs(answer, task, observation=None):
    inputs = {
        "answer.answer": Artifact("answer.answer", ArtifactType.ANSWER, Visibility.PUBLIC, answer, "answer"),
        "source.task": Artifact("source.task", ArtifactType.TASK, Visibility.HIDDEN, task, "source"),
    }
    if observation is not None:
        inputs["run.obs"] = Artifact("run.obs", ArtifactType.CERTIFICATE, Visibility.HIDDEN, observation, "run")
    return inputs


def _task(name: str) -> RolloutTask:
    row = ROWS[name]
    return RolloutTask(recipe_id="fixture", problem=row["question"], answer=row["dsl_answer"], answer_key=_key(name))


def test_gate_judges_through_the_key():
    assert answer_exact_gate(_inputs(_py("41/30"), _task("py_mixed"))).status is GateStatus.VERIFIED
    assert answer_exact_gate(_inputs(_py("41/31"), _task("py_mixed"))).status is GateStatus.REFUTED
    body = ROWS["lean_verdict"]["body"]
    assert answer_exact_gate(_inputs(_lean(body), _task("lean_verdict"))).status is GateStatus.UNAVAILABLE
    assert answer_exact_gate(_inputs(_lean(body), _task("lean_verdict"), OK)).status is GateStatus.VERIFIED


def test_gate_without_key_keeps_normalize_answer_and_refuses_tool_answers():
    task = RolloutTask(recipe_id="fixture", problem="What is 40 + 2?", answer="42")
    assert answer_exact_gate(_inputs("42", task)).status is GateStatus.VERIFIED
    assert answer_exact_gate(_inputs(_py("42"), task)).status is GateStatus.ERROR


def test_task_refuses_a_key_for_another_answer():
    with pytest.raises(ValueError):
        RolloutTask(recipe_id="fixture", problem="q", answer="1 11/30", answer_key=AnswerKey(answer="41/30", type="rational"))


def test_executor_rewards_a_python_tool_record_through_tool_record_v1():
    spec = build_rollout_graph("direct_answer_reward_v1").spec
    phases = dict(spec.phases)
    phases["answer"] = type(phases["answer"])(**{**_fields(phases["answer"]), "parser": "tool_record_v1"})
    from dataclasses import replace

    from olympiad_data.rl.compiler import RolloutGraphCompiler

    graph = RolloutGraphCompiler(
        registered_gates=frozenset(default_gates()), registered_parsers=frozenset(default_parsers())
    ).compile(replace(spec, phases=phases))

    def run(completion: str):
        return RolloutExecutor(
            graph, policy_runtime=ScriptedPolicyRuntime({"answer": completion}), parsers=default_parsers(), gates=default_gates()
        ).execute(_task("py_false0"))

    good = run(_record("py_false0"))
    assert good.terminal_status is TerminalStatus.SUCCESS and len(good.credit_events) == 1
    bad = run(_record("py_false0").replace("\nFalse\n", "\nTrue\n"))
    assert bad.terminal_status is TerminalStatus.FAILED and bad.credit_events == ()


def _fields(obj):
    return {name: getattr(obj, name) for name in obj.__dataclass_fields__}


# ---------------------------------------------------------------- one comparator: parity with admission


def _admission_verdict(row, response):
    from olympiad_data.tool_records import admission

    res = {"rc": 0, "err": "", "exc": "", "out": response + "\n"}
    code, _ = admission.judge_python(res, SimpleNamespace(answer=row["dsl_answer"]), (row["type"], row.get("read")))
    return code is None


@pytest.mark.parametrize("name", PY)
@pytest.mark.parametrize("mutate", [lambda t: t, lambda t: t.replace("1", "2", 1), lambda t: t.replace("3", "4", 1)])
def test_rl_and_admission_agree(name, mutate):
    row = ROWS[name]
    response = mutate(row["response"])
    assert judge(_py(response), _key(name)).equal is _admission_verdict(row, response)


# ---------------------------------------------------------------- numeric_verifier_distance reads the same value


def _distance(answer, name, **kw):
    signal = numeric_distance_signal("answer", answer, _key(name), tolerance=0.0, max_error=10.0, **kw)
    return signal, score_reward_route(RewardRouteId.NUMERIC_VERIFIER_DISTANCE, RewardSignalBundle(numeric_distances=(signal,)))


def test_numeric_distance_of_scalars():
    signal, score = _distance(_py("41/30"), "py_mixed")
    assert signal.applicable and signal.absolute_error == 0.0 and score.value == 1.0
    signal, score = _distance(_py("71/30"), "py_mixed")
    assert signal.applicable and signal.absolute_error == pytest.approx(1.0) and score.value == pytest.approx(0.9)
    signal, _ = _distance(_lean(_swap(ROWS["lean_value_paren"]["body"], "(-45)", "(-48)")), "lean_value_paren", observation=OK)
    assert signal.applicable and signal.absolute_error == pytest.approx(3.0)


def test_numeric_distance_never_pays_an_unequal_answer_as_exact():
    signal, score = _distance(_py("4105.50"), "py_decimal")  # value-equal, another numeral
    assert not signal.applicable and score.value == 0.0


@pytest.mark.parametrize("name, answer", [("py_tuple", "(3/19, '<', 33/74)"), ("py_realset", "EmptySet"), ("py_false0", "False")])
def test_numeric_distance_is_not_applicable_off_scalars(name, answer):
    signal, _ = _distance(_py(answer), name)
    assert not signal.applicable
