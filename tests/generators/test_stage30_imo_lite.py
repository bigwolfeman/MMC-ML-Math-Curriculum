from __future__ import annotations

import random

import olympiad_data.generators  # noqa: F401
from olympiad_data.curriculum.stages import MAX_STAGE, get_stage_config
from olympiad_data.generators.registry import GeneratorRegistry


EXPECTED_STAGE30 = {
    "30.1": "imo_lite_algebra_30_1",
    "30.2": "imo_lite_inequality_30_2",
    "30.3": "imo_lite_fe_30_3",
    "30.4": "imo_lite_geometry_30_4",
    "30.5": "imo_lite_number_theory_30_5",
    "30.6": "imo_lite_combinatorics_30_6",
    "30.7": "imo_lite_two_domain_30_7",
    "30.8": "imo_lite_three_domain_30_8",
    "30.9": "imo_lite_contradiction_30_9",
    "30.10": "imo_lite_construction_30_10",
    "30.11": "imo_lite_proof_repair_30_11",
    "30.12": "imo_lite_full_mixed_30_12",
}

FORBIDDEN_TRACE_TEXT = (
    "lane=",
    "route=",
    "stage=",
    "selected=",
    "choose_strategy:",
    "reject-invalid lane",
    "recognition_signal(",
    "matched_key=",
    "strategy=",
    "cue=",
)


def _trace_text(problem) -> str:
    return "\n".join(step.content for step in problem.steps)


def _assert_no_policy_leaks(problem) -> None:
    trace = _trace_text(problem)
    for token in FORBIDDEN_TRACE_TEXT:
        assert token not in trace


def test_stage30_curriculum_and_registry_are_complete():
    assert MAX_STAGE >= 30
    assert get_stage_config(30).name == "IMO-Lite Certified Proofs"

    for stage_id, generator_name in EXPECTED_STAGE30.items():
        assert get_stage_config(stage_id).parent_stage == 30
        assert GeneratorRegistry.for_stage(stage_id, instantiate=False) == [generator_name]


# Genuine multi-leaf IMO-lite assemblies (C3, >=2 independently-recomputed
# load-bearing leaves) after the 2026-07-20 C3Redesign uplift; 30.3 (finite
# functional-equation image) and 30.10 (single inversion formula) are genuinely
# atomic single computations and remain honest single-leaf proofs (C2).
_STAGE30_C3_STAGES = {"30.1", "30.2", "30.4", "30.5", "30.6", "30.7", "30.8", "30.9", "30.11", "30.12"}
_STAGE30_C2_STAGES = {"30.3", "30.10"}


def test_stage30_generators_emit_compact_certified_assembly_surface():
    for index, (stage_id, generator_name) in enumerate(EXPECTED_STAGE30.items(), start=1):
        problem = GeneratorRegistry.get(generator_name).generate(_rng=random.Random(3000 + index))
        lines = tuple(step.content for step in problem.steps)

        assert problem.stage == stage_id
        assert problem.difficulty == 1.0
        assert 8 <= len(lines) <= 26
        _assert_no_policy_leaks(problem)
        assert any(line.startswith("verified_by:") for line in lines)
        assert not any(line.startswith("formal_artifact:") for line in lines)
        assert not any("solver transcript" in line.lower() for line in lines)
        if stage_id in _STAGE30_C3_STAGES:
            # genuine multi-leaf assemblies: an assemble step citing >=2 leaves
            # and at least two independently-recomputed verified_by certificates.
            assert any(line.startswith("assemble:") for line in lines), stage_id
            verified_leaves = [line for line in lines if line.startswith("verified_by:")]
            assert len(verified_leaves) >= 2, (stage_id, verified_leaves)
        else:
            assert stage_id in _STAGE30_C2_STAGES, stage_id
            # honest single-leaf proofs: no assemble: liturgy, a compact route:
            # tactic token, and the trace-grammar rewrite's clean surface.
            assert any(line.startswith("route:") for line in lines)
            assert not any(line.startswith("legal_transform:") for line in lines)
            assert not any(line.startswith("signals:") for line in lines)
            assert not any(line.startswith("assemble:") for line in lines)


def test_stage30_selector_and_question_variety_are_broad_without_trace_noise():
    for index, (stage_id, generator_name) in enumerate(EXPECTED_STAGE30.items(), start=1):
        generator = GeneratorRegistry.get(generator_name)
        assert len(generator.problem_types) >= 9
        problems = [
            generator.generate(problem_type=problem_type, _rng=random.Random(30000 + index * 100 + offset))
            for offset, problem_type in enumerate(generator.problem_types)
        ]
        questions = {problem.question_template for problem in problems}

        assert len(questions) >= 8, stage_id
        for problem in problems:
            assert problem.problem_type == generator.problem_types[0]
            _assert_no_policy_leaks(problem)
