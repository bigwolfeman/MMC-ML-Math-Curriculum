import random
import re

from olympiad_data.certification import CertificationLevel, build_certification_report
from olympiad_data.generators import olympiad_capstone  # noqa: F401
from olympiad_data.generators.algebra import olympiad_expansion  # noqa: F401
from olympiad_data.generators.registry import GeneratorRegistry
from olympiad_data.traces.strategy import verify_strategy_trace


CAPSTONE_ROWS = (
    *olympiad_capstone._STAGE17,
    *olympiad_capstone._STAGE18,
    *olympiad_capstone._STAGE19,
    *olympiad_capstone._STAGE28,
)

CAPSTONE_GENERATORS = {row[0]: row[1] for row in CAPSTONE_ROWS}

# 17.8-17.15 were migrated to the route-then-execute grammar (family_17); they
# no longer emit the old recognition liturgy (legal_transform:/reject:/
# check_fit:) and instead execute the chosen opening to a computed answer.
MIGRATED_17 = {"17.8", "17.9", "17.10", "17.11", "17.12", "17.13", "17.14", "17.15"}

# 18.9-18.16 were migrated to the band-B family-18 grammar: grounded questions,
# a compact `use:` tactic (no legal_transform:/signals: prose, no marker=/lane=
# generator vocabulary), and a computed value promoted into the answer.
MIGRATED_18 = {"18.9", "18.10", "18.11", "18.12", "18.13", "18.14", "18.15", "18.16"}


def _assert_migrated18_grammar(problem) -> None:
    trace = _trace(problem)
    surface = _surface(problem)
    assert any(s.content.startswith("use:") for s in problem.steps), trace
    assert problem.steps[-1].content.startswith("answer:"), trace
    for forbidden in ("legal_transform:", "signals:", "recognize:", "strategy=", "route:"):
        assert forbidden not in trace, (forbidden, trace)
    # the decorative generator vocabulary must be gone from the whole surface
    for forbidden in ("marker=", "lane="):
        assert forbidden not in surface, (forbidden, surface)
    assert _ids_defined_before_use(problem), trace


def _assert_route_grammar(problem) -> None:
    trace = _trace(problem)
    routes = [s.content for s in problem.steps if s.content.startswith("route:")]
    assert len(routes) == 1, trace
    assert any(s.content.startswith("gate:") and "✗" in s.content for s in problem.steps), trace
    assert problem.steps[-1].content.startswith("answer:"), trace
    for forbidden in ("legal_transform:", "reject:", "check_fit:", "true={", "false={", "candidates={"):
        assert forbidden not in trace, (forbidden, trace)

STAGE22_GENERATORS = {
    "22.1": "homogenize_then_inequality_22_1",
    "22.2": "normalize_uvw_symmetric_22_2",
    "22.3": "jensen_tangent_proof_22_3",
    "22.4": "sos_proof_assembly_22_4",
    "22.5": "equality_case_prove_reject_22_5",
    "22.6": "fe_existence_uniqueness_proof_22_6",
    "22.7": "fe_domain_specific_proof_22_7",
    "22.8": "fe_composition_orbit_proof_22_8",
    "22.9": "fe_parameter_classification_22_9",
    "22.10": "inequality_fe_mixed_bound_22_10",
    "22.11": "invalid_theorem_distractor_rejection_22_11",
    "22.12": "multi_branch_proof_assembly_22_12",
}


def _surface(problem) -> str:
    return "\n".join([problem.question_template, problem.answer, *(step.content for step in problem.steps)])


def _trace(problem) -> str:
    return "\n".join(step.content for step in problem.steps)


def _assert_no_trace_labels(problem) -> None:
    # 19.x / 28.x proof-assembly were migrated to the canonical route: grammar
    # (trace-grammar rewrite): the old signals:/legal_transform: liturgy is gone,
    # replaced by a single compact route: tactic token. This asserts the new
    # contract (route:/use: present, zero skeleton liturgy), not the old one.
    trace = _trace(problem)
    for forbidden in ("strategy=", "strategy: key=", "recognize:", "cue=", "route=", "branch=",
                      "legal_transform:", "signals:"):
        assert forbidden not in trace, (forbidden, trace)
    assert any(s.content.startswith(("route:", "use:")) for s in problem.steps), trace


def _ids_defined_before_use(problem) -> bool:
    known: set[str] = set()
    for step in problem.steps:
        line = step.content
        if line.startswith(("claim:", "lemma:")):
            match = re.match(r"(?:claim|lemma):\s+([A-Z][A-Za-z0-9_]*)\b", line)
            if match:
                known.add(match.group(1))
        if line.startswith(("depends_on:", "dependency:", "assemble:")):
            refs = set(re.findall(r"\b([A-Z][A-Za-z0-9_]*)\b", line[line.rfind("{") : line.rfind("}") + 1]))
            if not refs <= known:
                return False
    return True


def test_stage17_19_24_capstone_generators_register_exact_new_substages():
    for stage_id, name in CAPSTONE_GENERATORS.items():
        assert GeneratorRegistry.for_stage(stage_id, instantiate=False) == [name]


def test_stage22_generators_are_registered_by_algebra_expansion_owner():
    for stage_id, name in STAGE22_GENERATORS.items():
        assert GeneratorRegistry.for_stage(stage_id, instantiate=False) == [name]


def test_capstone_generators_emit_valid_strategy_traces():
    for stage_id, name in CAPSTONE_GENERATORS.items():
        gen = GeneratorRegistry.get(name)
        for seed in range(32):
            problem = gen.generate(difficulty=0.3, _rng=random.Random(seed))
            report = verify_strategy_trace(problem.steps)
            surface = _surface(problem)

            assert problem.stage == stage_id
            assert problem.difficulty == 1.0
            assert problem.problem_type in gen.problem_types
            # 28.8 computes its CRT merge (4 lines) beside three leaves: 22 lines, 506 tokens
            # at most over seeds 1-400 (2026-11-06, Q-DSL W4). The 512-token gate is the real
            # bound; this line count only catches a runaway trace.
            assert 7 <= len(problem.steps) <= (22 if stage_id == "28.8" else 18)
            assert report.valid, report.errors
            if stage_id in MIGRATED_17:
                _assert_route_grammar(problem)
            elif stage_id in MIGRATED_18:
                _assert_migrated18_grammar(problem)
            else:
                _assert_no_trace_labels(problem)
                assert _ids_defined_before_use(problem), surface
            assert "{{" not in surface
            assert "}}" not in surface
            assert "TODO" not in surface
            assert "placeholder" not in surface.lower()


def test_stage22_expansion_generators_emit_valid_strategy_traces():
    # Band-B family-22 rewrite: stage 22 emits plain single-leaf computations
    # bound to real oracles (route: tactic, computed answer), NOT the old
    # signals:/legal_transform: assembly liturgy with a constant status answer.
    for stage_id, name in STAGE22_GENERATORS.items():
        gen = GeneratorRegistry.get(name)
        for seed in range(16):
            problem = gen.generate(difficulty=0.3, _rng=random.Random(seed))
            report = verify_strategy_trace(problem.steps)
            surface = _surface(problem)
            trace = _trace(problem)

            assert problem.stage == stage_id
            assert problem.difficulty == 1.0
            assert problem.problem_type in gen.problem_types
            assert report.valid, report.errors
            # new grammar: a compact route: tactic, no prose, no phantom oracles,
            # a computed answer channel
            assert any(s.content.startswith("route:") for s in problem.steps), trace
            assert "signals:" not in trace
            assert "legal_transform:" not in trace
            assert problem.answer != "proof leaf assembled"
            for phantom in (
                "algebra_homogenized_gap",
                "fe_domain_substitution",
                "fe_existence_uniqueness",
                "branch_repair_mod3",
            ):
                assert phantom not in trace, phantom
            assert "{{" not in surface
            assert "}}" not in surface
            assert "TODO" not in surface
            assert "placeholder" not in surface.lower()


def test_stage17_recognition_traces_reject_distractors_and_execute():
    # family_17: 17.8-17.15 now REJECT the tempting move in a gate ✗ line and
    # EXECUTE the legal route to a computed answer (a wrong route can no longer
    # reach the right answer by liturgy).
    for stage_id, name in CAPSTONE_GENERATORS.items():
        if not stage_id.startswith("17."):
            continue
        assert stage_id in MIGRATED_17
        for seed in (17, 91, 204):
            problem = GeneratorRegistry.get(name).generate(_rng=random.Random(seed))
            _assert_route_grammar(problem)
            report = build_certification_report(problem, policy="olympiad_certified")
            assert report.accepted, (name, seed, report.checks)
            assert report.achieved_level is CertificationLevel.C2_PROOF_LEAF


def test_capstone_assembly_traces_have_declared_dependency_graphs():
    for stage_id, name in CAPSTONE_GENERATORS.items():
        if not stage_id.startswith(("18.", "19.", "28.")):
            continue
        problem = GeneratorRegistry.get(name).generate(_rng=random.Random(2400))
        trace = "\n".join(step.content for step in problem.steps)

        if stage_id in MIGRATED_18:
            # family-18 grammar: dependency-graph integrity where an assembly is
            # present; leaf-verification substages need not carry a P0 assembly.
            _assert_migrated18_grammar(problem)
            if "assemble:" in trace:
                assert "lemma:" in trace and "depends_on:" in trace, trace
            elif "prove_leaf:" in trace:
                assert "verified_by:" in trace, trace
            continue

        assert "claim: P0" in trace
        if "assemble:" in trace:
            assert "lemma:" in trace
            assert "depends_on:" in trace
        elif "prove_leaf:" in trace:
            assert "verified_by:" in trace
        else:
            assert "depends_on:" in trace or "precondition_check:" in trace
        assert _ids_defined_before_use(problem), trace


def test_capstone_edge_samples_reach_zero_and_magnitude_borders():
    combined = "\n".join(
        _surface(GeneratorRegistry.get(name).generate(problem_type="edge", _rng=random.Random(seed)))
        for name in CAPSTONE_GENERATORS.values()
        for seed in range(20)
    )

    assert "0" in combined
    assert "1,000" in combined or "100,000" in combined
    # `missing_precondition` survives in the still-liturgical assembly stages
    # (e.g. 19.17); `low_snr` was retired with the 17.8-17.15 route migration.
    assert "missing_precondition" in combined
