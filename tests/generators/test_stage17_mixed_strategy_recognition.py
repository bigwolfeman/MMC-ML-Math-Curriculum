"""Stage 17 strategy-selection tests (route-then-execute rewrite, family_17).

The pre-rewrite generators leaked the classification labels into ``given:`` and
answered a constant strategy string; recognition was never consequential. The
rewrite executes the chosen opening to a computed answer, carries the machine
inputs on ``cert_payload``, and the oracle recomputes the answer (refusing a
tampered one). These tests pin that contract.
"""

import dataclasses
import random

import olympiad_data.generators  # noqa: F401
from olympiad_data.certification import CertificationLevel, build_certification_report
from olympiad_data.core.types import Domain
from olympiad_data.generators.cert_payload import decode_cert_payload
from olympiad_data.generators.registry import GeneratorRegistry
from olympiad_data.generators.strategy_routes import LANE_ROUTES, recompute
from olympiad_data.traces.strategy import verify_strategy_trace


STAGE17_GENERATORS = {
    "17.1": ("algebra_vs_inequality_17_1", Domain.ALGEBRA),
    "17.2": ("geometry_vs_algebraization_17_2", Domain.GEOMETRY),
    "17.3": ("counting_vs_recurrence_17_3", Domain.COMBINATORICS),
    "17.4": ("number_theory_vs_bounding_17_4", Domain.NUMBER_THEORY),
    "17.5": ("invariant_recognition_17_5", Domain.COMBINATORICS),
    "17.6": ("substitution_recognition_17_6", Domain.ALGEBRA),
    "17.7": ("theorem_recognition_mixed_17_7", Domain.GEOMETRY),
}

# The old liturgy surface must be gone: no leaked truth-label sets, no constant
# strategy-string answer channel, no generator-internal lane vocabulary.
FORBIDDEN_STRINGS = (
    "true={",
    "false={",
    "candidates={",
    "choice:",
    "check_fit:",
    "precondition_check:",
    "signals:",
    "legal_transform:",
    "reject:",
    "lane=",
    "TODO",
    "placeholder",
)


def _surface(problem) -> str:
    return "\n".join([problem.question_template, problem.answer, *(step.content for step in problem.steps)])


def _trace(problem) -> str:
    return "\n".join(step.content for step in problem.steps)


def test_stage17_generators_register_exact_substages():
    for stage_id, (name, _domain) in STAGE17_GENERATORS.items():
        assert GeneratorRegistry.for_stage(stage_id, instantiate=False) == [name]


def test_stage17_traces_are_valid_and_route_shaped():
    for stage_id, (name, domain) in STAGE17_GENERATORS.items():
        gen = GeneratorRegistry.get(name)
        for seed in range(120):
            problem = gen.generate(_rng=random.Random(seed))
            report = verify_strategy_trace(problem.steps)
            surface = _surface(problem)

            assert problem.stage == stage_id
            assert problem.domain == domain
            assert problem.difficulty == 1.0
            assert report.valid, (name, seed, report.errors)
            # exactly one route: atom, and it is a legal opening for the lane
            routes = [s.content for s in problem.steps if s.content.startswith("route:")]
            assert len(routes) == 1, (name, seed, routes)
            route = routes[0].removeprefix("route:").strip()
            assert route in LANE_ROUTES[stage_id], (name, seed, route)
            # a rejected distractor gate with the ✗ mark is present
            assert any(s.content.startswith("gate:") and "✗" in s.content for s in problem.steps), (name, seed)
            # answer is a consequence, not a constant status string
            assert problem.answer, (name, seed)
            assert not any(bad in surface for bad in FORBIDDEN_STRINGS), (name, seed, surface)


def test_stage17_problem_types_are_reachable():
    for _stage_id, (name, _domain) in STAGE17_GENERATORS.items():
        gen = GeneratorRegistry.get(name)
        for seed, problem_type in enumerate(gen.problem_types, start=900):
            problem = gen.generate(problem_type=problem_type, _rng=random.Random(seed))
            assert problem.problem_type == problem_type
            assert verify_strategy_trace(problem.steps).valid


def test_stage17_answers_recompute_from_payload():
    """The stated answer is exactly the executed route result on the inputs."""
    for _stage_id, (name, _domain) in STAGE17_GENERATORS.items():
        gen = GeneratorRegistry.get(name)
        for pt in gen.problem_types:
            for seed in range(120):
                problem = gen.generate(problem_type=pt, _rng=random.Random(seed))
                payload = decode_cert_payload(problem.cert_payload)
                assert payload is not None and payload["family"] == "stage17_route"
                expected, _numeric = recompute(payload["route"], payload["inputs"])
                assert problem.answer == expected, (name, pt, seed, problem.answer, expected)


def test_stage17_is_byte_identical_deterministic():
    for _stage_id, (name, _domain) in STAGE17_GENERATORS.items():
        gen = GeneratorRegistry.get(name)
        for pt in gen.problem_types:
            for seed in range(40):
                a = gen.generate(problem_type=pt, _rng=random.Random(seed))
                b = gen.generate(problem_type=pt, _rng=random.Random(seed))
                assert a.question_template == b.question_template
                assert a.answer == b.answer
                assert [s.content for s in a.steps] == [s.content for s in b.steps]
                assert a.cert_payload == b.cert_payload


def test_stage17_lanes_are_not_constant_answer():
    """Each (generator, lane) yields many distinct (question, answer) pairs."""
    for _stage_id, (name, _domain) in STAGE17_GENERATORS.items():
        gen = GeneratorRegistry.get(name)
        for pt in gen.problem_types:
            pairs = {
                (p.question_template, p.answer)
                for p in (gen.generate(problem_type=pt, _rng=random.Random(seed)) for seed in range(200))
            }
            answers = {a for _q, a in pairs}
            assert len(pairs) >= 40, (name, pt, len(pairs))
            assert len(answers) >= 2, (name, pt)


def test_stage17_samples_are_olympiad_certified_c2():
    for _stage_id, (name, _domain) in STAGE17_GENERATORS.items():
        gen = GeneratorRegistry.get(name)
        for pt in gen.problem_types:
            for seed in range(24):
                problem = gen.generate(problem_type=pt, _rng=random.Random(seed))
                report = build_certification_report(problem, policy="olympiad_certified")
                assert report.accepted, (name, pt, seed, report.checks)
                assert report.achieved_level is CertificationLevel.C2_PROOF_LEAF
                assert any(c.id == "stage17_route_execution" for c in report.checks)


def test_stage17_tampered_answer_is_refuted():
    """A mutated answer must lose C2 — the oracle recomputes independently."""
    for _stage_id, (name, _domain) in STAGE17_GENERATORS.items():
        gen = GeneratorRegistry.get(name)
        for pt in gen.problem_types:
            for seed in range(24):
                problem = gen.generate(problem_type=pt, _rng=random.Random(seed))
                tampered = dataclasses.replace(problem, answer=problem.answer + "0")
                report = build_certification_report(tampered, policy="olympiad_certified")
                assert not (
                    report.accepted and report.achieved_level is CertificationLevel.C2_PROOF_LEAF
                ), (name, pt, seed)


def test_stage17_question_templates_vary():
    for _stage_id, (name, _domain) in STAGE17_GENERATORS.items():
        gen = GeneratorRegistry.get(name)
        heads = {
            gen.generate(_rng=random.Random(seed)).question_template.split("$", 1)[0]
            for seed in range(40)
        }
        assert len(heads) >= 4, name
