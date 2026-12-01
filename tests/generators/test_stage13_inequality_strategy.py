"""Stage 13.1-13.8 inequality strategy — 2026-07-19 trace-grammar rewrite.

The old surface (signals:/legal_transform:/bound: prose skeleton, dead _lane
rng, constant-4 homogenized lane, magic-jump roots, 10^9 magnitudes) is gone.
Every trace is built through trace_dsl.Trace, so these tests assert the new
canonical grammar, groundedness, determinism, and per-lane answer diversity.
"""

import random
import re

import olympiad_data.generators  # noqa: F401
from olympiad_data.certification import CertificationLevel, build_certification_report
from olympiad_data.core.types import Domain
from olympiad_data.generators.registry import GeneratorRegistry
from olympiad_data.traces.strategy import verify_strategy_trace


STAGE13 = {
    "13.1": ("am_gm_direct_13_1", ["positive_reciprocal_minimum", "weighted_am_gm_minimum", "ratio_pair_minimum"]),
    "13.2": ("cauchy_engel_13_2", ["weighted_two_variable_minimum", "three_variable_engel_minimum"]),
    "13.3": ("rearrangement_ordering_13_3", ["max_pairing", "min_pairing"]),
    "13.4": ("monotonic_bound_13_4", ["linear_endpoint_bound", "negative_reciprocal_endpoint"]),
    "13.5": ("equality_case_tracking_13_5", ["fixed_sum_square_minimum"]),
    "13.6": ("symmetric_reduction_13_6", ["fixed_sum_product_maximum", "uvw_pairwise_sum_maximum"]),
    "13.7": ("interval_splitting_13_7", ["absolute_value_interval_maximum"]),
    "13.8": ("prove_extremum_13_8", ["completed_square_minimum", "completed_square_maximum", "sos_two_variable_minimum"]),
}

# Old-grammar prose surfaces that must NOT reappear.
_FORBIDDEN = ("signals:", "legal_transform:", "bound:", "equality_case:", "check_endpoint:", "normalize:", "reduce_to:", "cuberoot", "TODO", "placeholder", "+-", "+ -", "--")


def _surface(problem) -> str:
    return "\n".join([problem.question_template, problem.answer, *(s.content for s in problem.steps)])


def test_stage13_generators_register_exact_substages():
    for stage_id, (name, _pts) in STAGE13.items():
        assert GeneratorRegistry.for_stage(stage_id, instantiate=False) == [name]


def test_stage13_traces_are_valid_grounded_and_deterministic():
    for stage_id, (name, pts) in STAGE13.items():
        gen = GeneratorRegistry.get(name)
        assert set(gen.problem_types) == set(pts)
        for pt in pts:
            for seed in range(40):
                p = gen.generate(problem_type=pt, _rng=random.Random(seed))
                p2 = gen.generate(problem_type=pt, _rng=random.Random(seed))

                assert p.stage == stage_id
                assert p.domain == Domain.ALGEBRA
                assert p.problem_type == pt
                # determinism: byte-identical question + trace + answer
                assert _surface(p) == _surface(p2), (name, pt, seed)
                # runtime strategy validator accepts the new grammar
                report = verify_strategy_trace(p.steps)
                assert report.valid, (name, pt, seed, report.errors)
                # step-token budget + training char budget (<512-token proxy)
                assert len(p.steps) <= 10
                assert sum(len(s.content) for s in p.steps) <= 400
                surface = _surface(p)
                for bad in _FORBIDDEN:
                    assert bad not in surface, (name, pt, bad)
                # first line given:, has a tactic, last is answer:
                contents = [s.content for s in p.steps]
                assert contents[0].startswith("given:")
                assert contents[-1].startswith("answer:")
                assert any(c.startswith(("use:", "route:")) for c in contents)


def test_stage13_answer_diversity_no_collapse():
    """No lane may collapse to a near-constant answer (the audit's core bug)."""
    for _stage_id, (name, pts) in STAGE13.items():
        gen = GeneratorRegistry.get(name)
        for pt in pts:
            answers = [gen.generate(problem_type=pt, _rng=random.Random(s)).answer for s in range(200)]
            questions = {re.sub(r"-?\d[\d,]*", "#", gen.generate(problem_type=pt, _rng=random.Random(s)).question_template) for s in range(200)}
            distinct = len(set(answers))
            top = max(answers.count(a) for a in set(answers))
            assert distinct >= 5, (name, pt, distinct)
            assert top / len(answers) <= 0.15, (name, pt, top)
            assert len(questions) >= 3, (name, pt, len(questions))


def test_stage13_certify_c2_and_refute_wrong_answer():
    from dataclasses import replace

    for _stage_id, (name, pts) in STAGE13.items():
        gen = GeneratorRegistry.get(name)
        for pt in pts:
            p = gen.generate(problem_type=pt, _rng=random.Random(7))
            report = build_certification_report(p, required_level="C2")
            assert report.accepted, (name, pt, report.checks)
            assert report.achieved_level is CertificationLevel.C2_PROOF_LEAF
            assert any(
                c.backend == "python-algebra-oracle" and c.id.startswith("ineq_") and c.status.value == "verified"
                for c in report.checks
            ), (name, pt)

            digits = "".join(ch for ch in p.answer if ch.isdigit()) or "0"
            bad = replace(p, answer=str(int(digits) + 13), symbolic_answer=str(int(digits) + 13))
            bad_report = build_certification_report(bad, required_level="C2")
            assert any(
                c.backend == "python-algebra-oracle" and c.id.startswith("ineq_") and c.status.value == "refuted"
                for c in bad_report.checks
            ), (name, pt)
