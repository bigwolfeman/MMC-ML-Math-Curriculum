import random

import pytest

import olympiad_data.generators  # noqa: F401
from olympiad_data.certification import CertificationLevel, build_certification_report
from olympiad_data.core.types import Domain
from olympiad_data.generators.registry import GeneratorRegistry
from olympiad_data.traces.strategy import verify_strategy_trace


# stage_id -> (generator name, domain, expected trace-step count)
STAGE18_GENERATORS = {
    "18.1": ("claim_extraction_18_1", Domain.ALGEBRA, 9),
    "18.2": ("lemma_dependency_graph_18_2", Domain.ALGEBRA, None),  # varies by shape
    "18.3": ("givens_goal_normalization_18_3", Domain.ALGEBRA, 10),
    "18.4": ("algebra_leaf_verification_18_4", Domain.ALGEBRA, 9),
    "18.5": ("geometry_leaf_verification_18_5", Domain.GEOMETRY, 8),
    "18.6": ("contradiction_skeleton_18_6", Domain.NUMBER_THEORY, 9),
    "18.7": ("case_proof_skeleton_18_7", Domain.ALGEBRA, 9),
    "18.8": ("proof_assembly_18_8", Domain.ALGEBRA, 11),
}

# answers that are legitimately a proof-verdict / partition string rather than a
# single computed integer (documented low-entropy edges).
_STATUS_ANSWER_STAGES = {"18.6", "18.7"}


def _trace(problem) -> str:
    return "\n".join(step.content for step in problem.steps)


def _surface(problem) -> str:
    return "\n".join([problem.question_template, problem.answer, *(step.content for step in problem.steps)])


def test_stage18_generators_register_exact_substages():
    for stage_id, (name, _domain, _steps) in STAGE18_GENERATORS.items():
        assert GeneratorRegistry.for_stage(stage_id, instantiate=False) == [name]


def test_stage18_traces_are_valid_and_carry_a_tactic_but_no_prose():
    for stage_id, (name, domain, steps) in STAGE18_GENERATORS.items():
        gen = GeneratorRegistry.get(name)
        for seed in range(80):
            problem = gen.generate(difficulty=0.2, _rng=random.Random(seed))
            report = verify_strategy_trace(problem.steps)
            trace = _trace(problem)

            assert problem.stage == stage_id
            assert problem.domain == domain
            assert problem.problem_type in gen.problem_types
            assert report.valid, report.errors
            if steps is not None:
                assert len(problem.steps) == steps
            # the deleted English-prose lines must be gone
            assert "signals:" not in trace
            assert "legal_transform:" not in trace
            assert "direct_signal" not in trace
            # a compact tactic token must be present (route:/use: contract)
            assert "use:" in trace
            surface = _surface(problem)
            assert "{{" not in surface and "}}" not in surface
            assert "TODO" not in surface
            assert "placeholder" not in surface.lower()


def test_stage18_problem_types_are_reachable():
    for _stage_id, (name, _domain, _steps) in STAGE18_GENERATORS.items():
        gen = GeneratorRegistry.get(name)
        for seed, problem_type in enumerate(gen.problem_types, start=1100):
            problem = gen.generate(problem_type=problem_type, difficulty=1.0, _rng=random.Random(seed))
            assert problem.problem_type == problem_type
            assert verify_strategy_trace(problem.steps).valid


def test_stage18_answer_is_the_computed_leaf_value_not_a_status_string():
    """The 10x-weighted answer channel must carry the computed content, ending in
    an `answer:` trace line that matches problem.answer."""
    banned = {"proof leaf assembled", "assembled proof", "contradiction skeleton"}
    for stage_id, (name, _domain, _steps) in STAGE18_GENERATORS.items():
        gen = GeneratorRegistry.get(name)
        for seed in range(60):
            problem = gen.generate(_rng=random.Random(seed))
            assert problem.answer.strip() not in banned, (stage_id, problem.answer)
            answer_lines = [s.content for s in problem.steps if s.content.startswith("answer:")]
            assert answer_lines, (stage_id, "no answer: line")
            assert answer_lines[-1].removeprefix("answer:").strip() == problem.answer.strip()
            if stage_id not in _STATUS_ANSWER_STAGES:
                # a computed numeric/order answer, never a constant English status
                assert any(ch.isdigit() for ch in problem.answer) or "," in problem.answer


def test_stage18_certifies_at_c2_proof_leaf():
    for stage_id, (name, _domain, _steps) in STAGE18_GENERATORS.items():
        gen = GeneratorRegistry.get(name)
        for seed in range(40):
            problem = gen.generate(_rng=random.Random(seed))
            report = build_certification_report(problem)
            assert report.achieved_level is CertificationLevel.C2_PROOF_LEAF, (
                stage_id,
                report.achieved_level,
            )


def test_stage18_is_deterministic_and_grounded():
    """Same seed -> byte-identical problem; and the question states the data the
    trace consumes (no same-question -> different-trace)."""
    for stage_id, (name, _domain, _steps) in STAGE18_GENERATORS.items():
        gen = GeneratorRegistry.get(name)
        seen: dict[str, str] = {}
        for seed in range(120):
            a = gen.generate(_rng=random.Random(seed))
            b = gen.generate(_rng=random.Random(seed))
            sig_a = (a.question_template, a.answer, tuple(s.content for s in a.steps))
            sig_b = (b.question_template, b.answer, tuple(s.content for s in b.steps))
            assert sig_a == sig_b, stage_id
            # grounding: a question maps to exactly one trace+answer
            key = a.question_template
            val = a.answer + "||" + _trace(a)
            if key in seen:
                assert seen[key] == val, (stage_id, "same question -> different trace/answer")
            seen[key] = val


def test_stage18_lanes_are_not_answer_collapsed():
    """Every computational lane must vary its answer across seeds; only the
    documented partition/verdict lanes may hold a constant answer."""
    documented_constant = {
        ("18.2", "cycle_reject_dependency_graph"),
        ("18.4", "verify_equality_gap_leaf"),
        ("18.7", "parity_branch_coverage_atom"),
        ("18.7", "mod3_branch_coverage_atom"),
        ("18.7", "mod4_branch_coverage_atom"),
        ("18.7", "mod6_branch_coverage_atom"),
    }
    for stage_id, (name, _domain, _steps) in STAGE18_GENERATORS.items():
        gen = GeneratorRegistry.get(name)
        for ptype in gen.problem_types:
            answers = {
                gen.generate(problem_type=ptype, _rng=random.Random(seed)).answer
                for seed in range(60)
            }
            if (stage_id, ptype) in documented_constant:
                continue
            assert len(answers) >= 2, (stage_id, ptype, "answer collapsed")


def test_stage18_varies_moduli_that_were_previously_constant():
    """18.6 (QR modulus) and 18.7 (branch modulus) previously collapsed to a
    single modulus; the rewrite must exercise several."""
    qr = GeneratorRegistry.get("contradiction_skeleton_18_6")
    qr_mods = set()
    for seed in range(200):
        trace = _trace(qr.generate(_rng=random.Random(seed)))
        import re

        qr_mods.add(re.search(r"modulus=(\d+)", trace).group(1))
    assert len(qr_mods) >= 3, qr_mods

    branch = GeneratorRegistry.get("case_proof_skeleton_18_7")
    br_mods = set()
    for pt in branch.problem_types:
        trace = _trace(branch.generate(problem_type=pt, _rng=random.Random(1)))
        import re

        br_mods.add(re.search(r"branch_exhaustive: modulus=(\d+)", trace).group(1))
    assert len(br_mods) >= 3, br_mods
