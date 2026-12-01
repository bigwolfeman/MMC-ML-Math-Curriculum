from __future__ import annotations

import random
import re
from dataclasses import replace

import olympiad_data.generators  # noqa: F401
from olympiad_data.certification import CertificationLevel, build_certification_report
from olympiad_data.generators.base import ReasoningStep
from olympiad_data.generators.registry import GeneratorRegistry


STAGE30_NAMES = tuple(
    GeneratorRegistry.for_stage(f"30.{index}", instantiate=False)[0]
    for index in range(1, 13)
)


def _check(report, check_id: str):
    return next(check for check in report.checks if check.id == check_id)


def _rewrite_problem(problem, old: str, new: str):
    return replace(
        problem,
        steps=tuple(
            ReasoningStep(
                content=step.content.replace(old, new),
                operation=step.operation,
                justification=step.justification,
            )
            for step in problem.steps
        ),
    )


# C3Redesign uplift (2026-07-20, maintainer FINAL): the capstone is now uniformly
# honest C3 wherever the math genuinely supports >=2 independently-recomputed
# load-bearing leaves. GENUINE 2-leaf assemblies (C3): 30.1 f(p)+f(q), 30.2
# a^2+b^2=(a-b)^2+2ab, 30.4 AB^2+AC^2, 30.5 CRT solvability+residue, 30.6
# graph+complement edge partition, 30.11 area witness+theorem repair, plus the
# original 30.7/8/9/12. Genuinely ATOMIC single computations that honestly stay
# C2: 30.3 (finite functional-equation image is one evaluation vector) and 30.10
# (single inversion formula R^2/(2d)). A documented honest C2 is a correct
# outcome, not a failure -- see the C3Redesign vlt thread.
_STAGE30_C3_SUBSTAGES = {1, 2, 4, 5, 6, 7, 8, 9, 11, 12}
_STAGE30_C2_SUBSTAGES = {3, 10}


def test_stage30_registered_substages_certify_at_honest_tier():
    for index, name in enumerate(STAGE30_NAMES, start=1):
        expected = (
            CertificationLevel.C3_PROOF_ASSEMBLY
            if index in _STAGE30_C3_SUBSTAGES
            else CertificationLevel.C2_PROOF_LEAF
        )
        assert (index in _STAGE30_C3_SUBSTAGES) ^ (index in _STAGE30_C2_SUBSTAGES)
        for problem_type in (None, "edge"):
            problem = GeneratorRegistry.get(name).generate(
                problem_type=problem_type,
                _rng=random.Random(3000 + index),
            )

            report = build_certification_report(problem, policy="olympiad_certified")

            assert report.accepted, (problem.stage, problem.problem_type, report.checks)
            assert report.required_level is expected
            assert report.achieved_level is expected
            if index in _STAGE30_C3_SUBSTAGES:
                assert _check(report, "proof_leaf_certificates").status.value == "verified"


def test_stage30_c3_assembly_policy_cannot_be_weakened_below_c3():
    # The anti-weakening floor applies to the GENUINE multi-leaf assemblies: a
    # caller-supplied required_level=C0 cannot drop them below their C3 policy
    # floor. Check a mixed-domain (30.7) and a same-domain uplift (30.2).
    for stage in ("30.7", "30.2"):
        name = GeneratorRegistry.for_stage(stage, instantiate=False)[0]
        problem = GeneratorRegistry.get(name).generate(_rng=random.Random(30))

        report = build_certification_report(
            problem,
            required_level="C0",
            policy="olympiad_certified",
        )

        assert report.accepted, stage
        assert report.required_level is CertificationLevel.C3_PROOF_ASSEMBLY, stage
        assert report.achieved_level is CertificationLevel.C3_PROOF_ASSEMBLY, stage


def _tier(problem):
    report = build_certification_report(problem, policy="olympiad_certified", use_z3=False)
    return report.achieved_level, report.accepted


def test_stage30_each_c3_leaf_is_independently_load_bearing():
    # Drop the whole assemble step -> must fall below C3 (the DAG is load-bearing).
    for index in sorted(_STAGE30_C3_SUBSTAGES):
        name = STAGE30_NAMES[index - 1]
        problem = GeneratorRegistry.get(name).generate(_rng=random.Random(3000 + index))
        level, _ = _tier(problem)
        assert level is CertificationLevel.C3_PROOF_ASSEMBLY, (problem.stage, level)

        no_assemble = replace(
            problem,
            steps=tuple(s for s in problem.steps if not s.content.strip().startswith("assemble:")),
        )
        level, accepted = _tier(no_assemble)
        assert level is not CertificationLevel.C3_PROOF_ASSEMBLY, (problem.stage, "DAG tamper leaked")
        assert not accepted, problem.stage


# Per-substage regexes locating EACH load-bearing leaf's recomputed value (or a
# structural line unique to one leaf). Corrupting one must drop below C3, proving
# each leaf is independently recomputed (not framed decoration).
_PER_LEAF_MARKERS = {
    1: (r"prove_leaf: L_p affine_value .*? value=([\d,]+)",
        r"prove_leaf: L_q affine_value .*? value=([\d,]+)"),
    2: (r"value=\(a-b\)\^2=([\d,]+)", r"value=2ab=([\d,]+)"),
    4: (r"check: AB\^2=([\d,]+)", r"check: AC\^2=([\d,]+)"),
    5: (r"gcd=(\d+) residue_gap", r"construct: x==(\d+) mod"),
    6: (r"L_edges regular_edges vertices=\d+ degree=\d+ edges=(\d+)",
        r"L_comp complement_edges vertices=\d+ degree=\d+ edges=(\d+)"),
    11: (r"area2=(\d+)",),
}


def _corrupt_group1(problem, pattern):
    regex = re.compile(pattern)

    def rewrite(content):
        match = regex.search(content)
        if match is None:
            return content
        return content[: match.start(1)] + "9999999" + content[match.end(1) :]

    changed = False
    new_steps = []
    for step in problem.steps:
        new_content = rewrite(step.content)
        changed = changed or new_content != step.content
        new_steps.append(
            ReasoningStep(content=new_content, operation=step.operation, justification=step.justification)
        )
    assert changed, pattern
    return replace(problem, steps=tuple(new_steps))


def test_stage30_each_load_bearing_leaf_value_tamper_refuses_c3():
    # The important anti-theater gate: corrupting EACH leaf's recomputed value
    # independently must drop the substage below C3 (0 leak).
    for index, patterns in _PER_LEAF_MARKERS.items():
        name = STAGE30_NAMES[index - 1]
        problem = GeneratorRegistry.get(name).generate(_rng=random.Random(3000 + index))
        assert _tier(problem)[0] is CertificationLevel.C3_PROOF_ASSEMBLY, problem.stage
        for pattern in patterns:
            tampered = _corrupt_group1(problem, pattern)
            level, accepted = _tier(tampered)
            assert level is not CertificationLevel.C3_PROOF_ASSEMBLY, (problem.stage, pattern, "leaf tamper leaked")
            assert not accepted, (problem.stage, pattern)


def test_stage30_two_leaf_answer_tamper_refuses_assembly():
    # Corrupting only the assembled answer (leaves untouched) must drop below C3
    # for every genuine 2-leaf assembly -- the answer is reconstructed from the
    # independently-recomputed leaves, so it cannot be asserted independently.
    for index in sorted(_STAGE30_C3_SUBSTAGES):
        name = STAGE30_NAMES[index - 1]
        problem = GeneratorRegistry.get(name).generate(_rng=random.Random(3000 + index))
        tampered = replace(problem, answer="999,999,999", symbolic_answer="999,999,999")
        level, accepted = _tier(tampered)
        assert level is not CertificationLevel.C3_PROOF_ASSEMBLY, (problem.stage, "answer tamper leaked")
        assert not accepted, problem.stage


def test_stage30_single_leaf_c2_requires_recomputed_value_not_assertion():
    # 30.10 is a genuinely atomic single-leaf proof (honest C2): the inversion
    # image radius R^2/(2d) is ONE recomputed value, not an assertion. Corrupting
    # the recomputed value refutes the leaf and drops below C2.
    name = GeneratorRegistry.for_stage("30.10", instantiate=False)[0]
    problem = GeneratorRegistry.get(name).generate(_rng=random.Random(30))
    tampered = _rewrite_problem(problem, f"image_radius={problem.answer}", "image_radius=999,999,999")

    report = build_certification_report(tampered, policy="olympiad_certified")

    assert not report.accepted
    leaf_check = _check(report, "geometry_inversion_formula")
    assert leaf_check.status.value == "refuted"


def test_stage30_wrong_external_certificate_refuses_assembly():
    name = GeneratorRegistry.for_stage("30.7", instantiate=False)[0]
    problem = GeneratorRegistry.get(name).generate(_rng=random.Random(30))
    tampered = _rewrite_problem(
        problem,
        "verified_by: L_nt <- nt_crt_pair",
        "verified_by: L_nt <- simple_graph_degree",
    )

    report = build_certification_report(tampered, policy="olympiad_certified", use_z3=False)

    assert not report.accepted
    leaf_check = _check(report, "proof_leaf_certificates")
    assert leaf_check.status.value == "unknown"
    assert any("L_nt->simple_graph_degree" in detail for detail in leaf_check.details)
