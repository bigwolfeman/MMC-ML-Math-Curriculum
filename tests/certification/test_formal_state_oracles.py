from __future__ import annotations

import random
from dataclasses import replace

import olympiad_data.generators  # noqa: F401
from olympiad_data.certification import CertificationLevel, build_certification_report
from olympiad_data.generators import olympiad_capstone  # noqa: F401
from olympiad_data.generators.registry import GeneratorRegistry


def _check(report, check_id: str):
    return next(check for check in report.checks if check.id == check_id)


def _replace_step(problem, old: str, new: str):
    return replace(
        problem,
        steps=tuple(
            replace(step, content=new if step.content == old else step.content)
            for step in problem.steps
        ),
    )


def test_generated_stage18_15_formal_atoms_reach_c2_schema_certification():
    problem = GeneratorRegistry.get("lean_shaped_atoms_18_15").generate(
        _rng=random.Random(18)
    )

    report = build_certification_report(problem, policy="olympiad_certified")

    assert report.accepted, report.checks
    assert report.achieved_level is CertificationLevel.C2_PROOF_LEAF
    check = _check(report, "formal_atom_schema")
    assert check.status.value == "verified"
    assert check.kind == "formal_atom_schema"


def test_formal_atom_schema_refutes_malformed_variable_declaration():
    original = GeneratorRegistry.get("lean_shaped_atoms_18_15").generate(
        _rng=random.Random(18)
    )
    normalize = next(step.content for step in original.steps if step.content.startswith("normalize:"))
    bad = _replace_step(
        original,
        normalize,
        "normalize: vars={x,n:Nat,A:Point}; hypotheses={H1,H2}; target=T",
    )

    report = build_certification_report(bad, policy="olympiad_certified")

    assert not report.accepted
    check = _check(report, "formal_atom_schema")
    assert check.status.value == "refuted"
    assert any("vars" in detail for detail in check.details)


def test_generated_stage18_1_claim_extraction_reaches_c2_schema_certification():
    problem = GeneratorRegistry.get("claim_extraction_18_1").generate(
        _rng=random.Random(1)
    )

    report = build_certification_report(problem, policy="olympiad_certified")

    assert report.accepted, report.checks
    assert report.achieved_level is CertificationLevel.C2_PROOF_LEAF
    check = _check(report, "formal_claim_schema")
    assert check.status.value == "verified"
    assert check.kind == "formal_claim_schema"


def test_formal_claim_schema_refutes_missing_claim_atom():
    original = GeneratorRegistry.get("claim_extraction_18_1").generate(
        _rng=random.Random(1)
    )
    # blank out a claim's atom ID -> the claim schema must refuse the trace
    claim_line = next(step.content for step in original.steps if step.content.startswith("claim: C"))
    bad = _replace_step(original, claim_line, "claim: =" + claim_line.split("=", 1)[1])

    report = build_certification_report(bad, policy="olympiad_certified")

    assert not report.accepted
    check = _check(report, "formal_claim_schema")
    assert check.status.value == "refuted"
    assert any("malformed claim" in detail for detail in check.details)


def test_generated_stage18_2_dependency_graph_reaches_c2_schema_certification():
    problem = GeneratorRegistry.get("lemma_dependency_graph_18_2").generate(
        _rng=random.Random(2)
    )

    report = build_certification_report(problem, policy="olympiad_certified")

    assert report.accepted, report.checks
    assert report.achieved_level is CertificationLevel.C2_PROOF_LEAF
    check = _check(report, "formal_dependency_schema")
    assert check.status.value == "verified"
    assert check.kind == "formal_dependency_schema"


def test_formal_dependency_schema_refutes_undeclared_dependency():
    import re

    # a merge shape guarantees a multi-dependency edge to corrupt
    original = GeneratorRegistry.get("lemma_dependency_graph_18_2").generate(
        problem_type="branch_merge_dependency_graph", _rng=random.Random(3)
    )
    dep_line = next(
        step.content
        for step in original.steps
        if step.content.startswith("depends_on:") and "," in step.content
    )
    inside = re.search(r"\{([^}]*)\}", dep_line).group(1)
    first = inside.split(",")[0].strip()
    bad_line = dep_line.replace("{" + inside + "}", "{" + first + ", " + first + "}")
    bad = _replace_step(original, dep_line, bad_line)

    report = build_certification_report(bad, policy="olympiad_certified")

    assert not report.accepted
    check = _check(report, "formal_dependency_schema")
    assert check.status.value == "refuted"
    assert any("repeats" in detail for detail in check.details)


def test_generated_stage18_6_contradiction_skeleton_reaches_c2_certificate():
    problem = GeneratorRegistry.get("contradiction_skeleton_18_6").generate(
        _rng=random.Random(6)
    )

    report = build_certification_report(problem, policy="olympiad_certified")

    assert report.accepted, report.checks
    assert report.achieved_level is CertificationLevel.C2_PROOF_LEAF
    check = _check(report, "nt_quadratic_residue_contradiction")
    assert check.status.value == "verified"
    assert check.kind == "contradiction_certificate"
