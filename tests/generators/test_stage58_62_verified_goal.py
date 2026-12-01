from __future__ import annotations

import base64
from collections import Counter
from dataclasses import replace
import json
import random

import olympiad_data.generators  # noqa: F401
from olympiad_data.certification import CertificationLevel, build_certification_report
from olympiad_data.curriculum.stages import SUBSTAGE_CONFIGS, get_stage_config, get_substages
from olympiad_data.generators.base import ReasoningStep
from olympiad_data.generators.registry import GeneratorRegistry
from olympiad_data.traces.strategy import verify_strategy_trace


ALL_STAGES_58_62 = tuple(
    stage
    for stage, config in sorted(
        SUBSTAGE_CONFIGS.items(),
        key=lambda item: tuple(int(part) for part in item[0].split("."))
        if "." in item[0] and item[0].replace(".", "").isdigit()
        else (999, 999),
    )
    if 58 <= config.parent_stage <= 62
)

ACTIVE_STAGES_58_62 = tuple(stage for root in range(58, 63) for stage in get_substages(root))

FORBIDDEN_TRACE_MARKERS = (
    "lane=",
    "route=",
    "stage=",
    "selected=",
    "choose_strategy:",
    "recognition_signal(",
    "matched_key=",
    "strategy=",
    "recognize:",
    "cue=",
    "variant=",
)

CHECK_IDS = {
    58: "verified_geometry_exact",
    59: "verified_inequality_exact",
    60: "verified_fe_exact",
    61: "verified_combinatorics_exact",
    62: "verified_mixed_assembly_exact",
}


def _trace_text(problem) -> str:
    return "\n".join(step.content for step in problem.steps)


def _payload(problem) -> dict[str, object]:
    # Stages 58-62 now carry the verification payload OFF-trace on cert_payload
    # (single JSON object; no base64 blob in the supervised trace).
    assert problem.cert_payload and problem.cert_payload.startswith("b64:"), problem.stage
    return json.loads(base64.urlsafe_b64decode(problem.cert_payload[4:].encode("ascii")).decode("utf-8"))


def _encode_payload(payload: dict[str, object]) -> str:
    raw = json.dumps(payload, sort_keys=True, separators=(",", ":")).encode("utf-8")
    return "b64:" + base64.urlsafe_b64encode(raw).decode("ascii")


def _replace_payload(problem, payload: dict[str, object]):
    return replace(problem, cert_payload=_encode_payload(payload))


def _is_assembly(problem) -> bool:
    return "proof_assembly" in problem.problem_type


def test_stage58_62_stage_configs_and_active_substages_exist():
    assert len(ALL_STAGES_58_62) == 55
    assert len(ACTIVE_STAGES_58_62) == 50
    for root in range(58, 63):
        assert len(get_substages(root)) == 10
    assert get_stage_config(58).name == "Verified Geometry Synthesis"
    assert get_stage_config(59).name == "Verified Inequalities and Extremal Algebra"
    assert get_stage_config(60).name == "Verified Functional Equations and Algebraic Laws"
    assert get_stage_config(61).name == "Verified Combinatorics and Discrete Structures"
    assert get_stage_config(62).name == "Mixed Verified Proof Assembly"


def test_stage58_62_all_substages_register_one_generator():
    for stage in ALL_STAGES_58_62:
        assert GeneratorRegistry.for_stage(stage, instantiate=False) == [
            f"verified_goal_{stage.replace('.', '_')}"
        ]


def test_stage58_62_generators_emit_policy_clean_valid_traces():
    for index, stage in enumerate(ALL_STAGES_58_62, start=1):
        name = GeneratorRegistry.for_stage(stage, instantiate=False)[0]
        problem = GeneratorRegistry.get(name).generate(_rng=random.Random(58000 + index))
        report = verify_strategy_trace(problem.steps, use_z3=False)
        trace = _trace_text(problem)

        assert problem.stage == stage
        assert report.valid, (stage, report.errors)
        # Payload is off-trace on cert_payload; the trace carries only the
        # symbolic recompute marker and NO base64 blob.
        assert "data=b64:" not in trace, (stage, trace)
        # 2026-09-04: the trace names no oracle and no generator. The leaf ->
        # check binding rides on cert_payload (`leaf_certificates`).
        assert "check: " in trace
        assert problem.cert_payload and problem.cert_payload.startswith("b64:"), stage
        assert "verified_by:" not in trace and "verified_goal" not in trace, (stage, trace)
        assert CHECK_IDS[int(stage.split('.', 1)[0])] not in trace, (stage, trace)
        assert "family=" not in trace and stage.replace(".", "_") not in trace, (stage, trace)
        for marker in FORBIDDEN_TRACE_MARKERS:
            assert marker not in trace, (stage, marker, trace)


def test_stage58_62_generators_certify_under_olympiad_policy():
    for index, stage in enumerate(ALL_STAGES_58_62, start=1):
        name = GeneratorRegistry.for_stage(stage, instantiate=False)[0]
        problem = GeneratorRegistry.get(name).generate(_rng=random.Random(59000 + index))
        report = build_certification_report(problem, policy="olympiad_certified", use_z3=False)

        assert report.accepted, (stage, report.required_level, report.achieved_level, report.checks)
        if _is_assembly(problem):
            assert report.achieved_level is CertificationLevel.C3_PROOF_ASSEMBLY
        else:
            assert report.achieved_level is CertificationLevel.C2_PROOF_LEAF


def test_stage58_62_case_families_are_reachable():
    for stage in ("58.2.2", "59.2.4", "60.2.2", "61.2.1", "62.6"):
        name = GeneratorRegistry.for_stage(stage, instantiate=False)[0]
        generator = GeneratorRegistry.get(name)
        case_lines = set()
        answers = set()

        for index, problem_type in enumerate(generator.problem_types):
            problem = generator.generate(problem_type=problem_type, _rng=random.Random(60000 + index))
            case_lines.update(line for line in _trace_text(problem).splitlines() if line.startswith("case:"))
            answers.add(problem.answer)

        # 2026-09-04: the `standard` lane emits no `case:` line; five edge lanes remain.
        assert len(case_lines) >= 5, (stage, case_lines)
        assert len(answers) >= 2, (stage, answers)


def test_stage58_62_question_surfaces_vary_but_trace_scaffold_stays_stable():
    """The certification scaffold is fixed; the derivation between it is not.

    This test used to assert the FULL op tuple equalled a hardcoded constant and
    that `len(operation_sequences) == 1` -- i.e. that the trace never varied
    across seeds. That is exactly the ceremony defect, written down as a
    requirement: bands 58-62 emitted a byte-identical trace body because
    `generate_reasoning()` returned `()`, and this test would have failed had
    anyone fixed it.

    The real invariant is the scaffold: the certification ops must appear, in
    this order, once per leaf where applicable. Between `claim:` and the first
    `prove_leaf:` there is now a derivation whose length legitimately varies
    with the data (crt2 searches a different number of candidates, sum_list
    accumulates a different number of terms), so op-sequence *variation* is now
    a sign of health rather than a regression.
    """
    # 2026-09-04: the envelope lost `claim:` (P0 finite_data declared),
    # `verified_by:` and `lemma:` -- machinery lines that named the oracle or
    # said nothing. What remains is the grammar-required shape.
    scaffold_leaf = ("given", "goal", "route", "prove_leaf", "check", "answer")
    # Honest-C3 assemblies (maintainer ruling 2026-07-19) emit >=2 independently
    # recomputed load-bearing leaves. The tested assembly stages (58.5, 62.3)
    # are two-leaf chains: two prove_leaf/verified_by/lemma lines and a single
    # depends_on edge (L2 <- {L1}) making L1 load-bearing.
    scaffold_assembly = (
        "given",
        "goal",
        "route",
        "prove_leaf",
        "prove_leaf",
        "depends_on",
        "assemble",
        "check",
        "answer",
    )
    # Ops a renderer may introduce. Anything outside this set appearing in a
    # trace means a renderer invented a step kind nobody has reviewed.
    derivation_ops = {"rw", "eval", "gate", "use"}

    def _is_subsequence(needle, haystack):
        it = iter(haystack)
        return all(op in it for op in needle)

    for index, stage in enumerate(("58.1", "58.5", "59.2.1", "60.3", "61.4", "62.3"), start=1):
        name = GeneratorRegistry.for_stage(stage, instantiate=False)[0]
        generator = GeneratorRegistry.get(name)
        questions = []
        derivation_lengths = set()
        suffix_counts = Counter()

        for seed in range(16):
            problem = generator.generate(_rng=random.Random(61000 + index * 100 + seed))
            questions.append(problem.question_template)
            suffix_counts[" ".join(problem.question_template.split()[-6:])] += 1

            ops = tuple(step.operation for step in problem.steps)
            scaffold = scaffold_assembly if _is_assembly(problem) else scaffold_leaf
            assert _is_subsequence(scaffold, ops), (stage, ops)

            extra = [op for op in ops if op not in scaffold_assembly]
            assert set(extra) <= derivation_ops, (stage, sorted(set(extra) - derivation_ops))
            # Every stage must actually derive something; an empty derivation is
            # the magic jump this effort removed.
            assert extra, f"{stage}: no derivation steps between the scaffold ops"
            derivation_lengths.add(len(extra))

        assert len(set(questions)) >= 6
        assert suffix_counts.most_common(1)[0][1] <= 8
        # NOTE: deliberately NOT asserting a single op sequence. The old test
        # required exactly one, which mandated a constant trace -- the ceremony
        # defect as a passing test. Derivation length is data-dependent now.
        assert derivation_lengths


def test_stage58_62_payloads_are_domain_specific_and_bound_to_visible_surface():
    expected_payload_keys = {
        58: "geometry",
        59: "inequality",
        60: "functional_equation",
        61: "combinatorics",
        62: "mixed",
    }
    for index, stage in enumerate(ACTIVE_STAGES_58_62, start=1):
        problem = GeneratorRegistry.get(f"verified_goal_{stage.replace('.', '_')}").generate(
            _rng=random.Random(62000 + index)
        )
        payload = _payload(problem)
        root = int(stage.split(".", 1)[0])

        assert payload["substage"] == stage
        assert payload["answer"] == problem.answer
        assert payload["check_id"] == CHECK_IDS[root]
        assert expected_payload_keys[root] in payload
        assert payload["surface"] in problem.question_template or payload["surface"] in _trace_text(problem)
        assert "variant=" not in problem.question_template
        assert "variant=" not in _trace_text(problem)


def test_verified_goal_oracle_refutes_tampered_answer_binding():
    problem = GeneratorRegistry.get("verified_goal_58_1").generate(_rng=random.Random(58))
    tampered = replace(problem, answer="tampered")
    report = build_certification_report(tampered, policy="olympiad_certified", use_z3=False)

    assert not report.accepted
    assert any(
        check.id == "verified_geometry_exact" and check.status.value == "refuted"
        for check in report.checks
    )


def _bump_leaf(payload: dict[str, object], index: int) -> None:
    """Corrupt the asserted value of leaf ``index`` (independent-recompute must catch it)."""
    leaf = payload["leaves"][index]
    value = leaf["value"]
    if isinstance(value, list):
        leaf["value"] = [value[0] + 1, *value[1:]]
    elif isinstance(value, int):
        leaf["value"] = value + 1
    else:
        leaf["value"] = "X" + str(value)


def test_verified_goal_oracle_refutes_tampered_payload_check():
    # One leaf-value corruption per family: the oracle recomputes every leaf
    # from the raw givens, so a wrong asserted value must refute. For the two
    # assembly stages we corrupt the FINAL (answer) leaf as well as an
    # intermediate leaf to prove each load-bearing leaf is independently pinned.
    cases = (
        ("verified_goal_58_3", 0),   # leaf stage: power-of-a-point value
        ("verified_goal_59_4", 0),   # leaf stage: bounded minimum
        ("verified_goal_60_3", 0),   # leaf stage: finite-table composition
        ("verified_goal_61_4", 0),   # leaf stage: Burnside orbit count
        ("verified_goal_62_5", 0),   # assembly: intermediate leaf (a+b)
        ("verified_goal_62_5", 1),   # assembly: answer leaf ((a+b) mod m)
    )

    for index, (generator_name, leaf_index) in enumerate(cases, start=1):
        problem = GeneratorRegistry.get(generator_name).generate(_rng=random.Random(63000 + index))
        payload = _payload(problem)
        _bump_leaf(payload, leaf_index)
        tampered = _replace_payload(problem, payload)
        report = build_certification_report(tampered, policy="olympiad_certified", use_z3=False)

        assert not report.accepted, (generator_name, leaf_index, payload, report.checks)
        assert any(check.status.value == "refuted" for check in report.checks)


def test_verified_goal_oracle_refutes_payload_surface_not_bound_to_visible_problem():
    problem = GeneratorRegistry.get("verified_goal_62_3").generate(_rng=random.Random(62))
    payload = _payload(problem)
    payload["surface"] = "leaf_output=999, downstream_input=999"
    tampered = _replace_payload(problem, payload)
    report = build_certification_report(tampered, policy="olympiad_certified", use_z3=False)

    assert not report.accepted
    assert any(
        check.id == "verified_mixed_assembly_exact"
        and any("surface is not bound" in detail for detail in check.details)
        for check in report.checks
    )
