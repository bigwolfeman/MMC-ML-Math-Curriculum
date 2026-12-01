"""Stage 38-40 abstract-algebra tests (2026-07-19 teens-band trace grammar).

The stage-38/39/40 generators were rewritten to the trace_dsl computation
grammar: real computations, ``route:``/``use:`` tactic lines, question-grounded
literals, and off-trace ``cert_payload`` verifier data. Stage 38 gained a
broken-Cayley-table negative sampler; stage 40 replaced the constant
``proof assembled`` liturgy with executed theorems. Only 38.18/39.16/40.12 are
genuine 2-leaf (honest-C3) assemblies; every other substage is a C2 computed
atom.
"""

from __future__ import annotations

import random
from collections import Counter
from dataclasses import replace

import olympiad_data.generators.abstract_algebra  # noqa: F401
from olympiad_data.certification import CertificationLevel, build_certification_report
from olympiad_data.generators.registry import GeneratorRegistry
from olympiad_data.traces.strategy import verify_strategy_trace

from ._line_budgets import line_budget

STAGE38 = tuple(f"38.{index}" for index in range(1, 19))
STAGE39 = tuple(f"39.{index}" for index in range(1, 17))
STAGE40 = tuple(f"40.{index}" for index in range(1, 13))
ALL_STAGES = STAGE38 + STAGE39 + STAGE40
C3_STAGES = {"38.18", "39.16", "40.12"}

FORBIDDEN_TRACE_MARKERS = (
    "lane=", "route=", "stage=", "selected=", "choose_strategy:", "matched_key=",
    "strategy=", "recognize:", "cue=", "{{", "}}",
)


def _gen(stage: str):
    return GeneratorRegistry.get(GeneratorRegistry.for_stage(stage, instantiate=False)[0])


def _trace_text(problem) -> str:
    return "\n".join(step.content for step in problem.steps)


def _surface_suffix(question: str) -> str:
    return " ".join(question.strip().split()[-6:])


def test_abstract_algebra_generators_register_every_owned_substage():
    for stage in STAGE38:
        assert GeneratorRegistry.for_stage(stage, instantiate=False) == [f"abstract_group_38_{stage.split('.')[1]}"]
    for stage in STAGE39:
        assert GeneratorRegistry.for_stage(stage, instantiate=False) == [f"abstract_ring_39_{stage.split('.')[1]}"]
    for stage in STAGE40:
        assert GeneratorRegistry.for_stage(stage, instantiate=False) == [f"abstract_algebra_assembly_40_{stage.split('.')[1]}"]


def test_abstract_algebra_question_surfaces_do_not_collapse_to_generic_suffixes():
    for index, stage in enumerate(ALL_STAGES, start=1):
        generator = _gen(stage)
        questions = tuple(
            generator.generate(_rng=random.Random(38000 + index * 100 + seed)).question_template
            for seed in range(12)
        )
        suffix_counts = Counter(_surface_suffix(q) for q in questions)
        assert len(set(questions)) >= 5, (stage, questions)
        assert suffix_counts.most_common(1)[0][1] <= 8, (stage, suffix_counts)


def test_abstract_algebra_traces_use_new_grammar_shape():
    for index, stage in enumerate(ALL_STAGES, start=1):
        generator = _gen(stage)
        for problem_type in (None, "edge"):
            problem = generator.generate(problem_type=problem_type, _rng=random.Random(index * 7))
            lines = tuple(step.content for step in problem.steps)
            report = verify_strategy_trace(problem.steps)

            assert report.valid, (stage, report.errors)
            cap = line_budget(stage)
            assert 3 <= len(lines) <= cap, (stage, len(lines))
            assert lines[0].startswith("given:")
            assert not lines[0].startswith("given: family=")
            assert any(line.startswith(("route:", "use:")) for line in lines)
            assert not any("b64:" in line for line in lines)
            assert problem.cert_payload and problem.cert_payload.startswith("b64:")


def test_abstract_algebra_traces_have_no_policy_markers():
    for index, stage in enumerate(ALL_STAGES, start=1):
        generator = _gen(stage)
        for seed in range(12):
            trace = _trace_text(generator.generate(_rng=random.Random(65000 + index * 100 + seed)))
            for marker in FORBIDDEN_TRACE_MARKERS:
                assert marker not in trace, (stage, marker, trace)


def test_every_abstract_algebra_substage_certifies_at_the_right_level():
    for index, stage in enumerate(ALL_STAGES, start=1):
        generator = _gen(stage)
        for seed in range(6):
            problem = generator.generate(_rng=random.Random(4100 + index * 13 + seed))
            report = build_certification_report(problem, policy="olympiad_certified", use_z3=False)
            expected = CertificationLevel.C3_PROOF_ASSEMBLY if stage in C3_STAGES else CertificationLevel.C2_PROOF_LEAF
            assert report.accepted, (stage, report.required_level, report.achieved_level, report.checks)
            assert report.required_level is expected, (stage, report.required_level)
            assert report.achieved_level is expected, (stage, report.achieved_level)


def test_c3_assemblies_are_genuine_two_leaf():
    for stage in sorted(C3_STAGES):
        generator = _gen(stage)
        problem = generator.generate(_rng=random.Random(999))
        report = build_certification_report(problem, policy="olympiad_certified", use_z3=False)
        leaf_check = next(c for c in report.checks if c.id == "proof_leaf_certificates")
        assert leaf_check.status.value == "verified", (stage, leaf_check.message)
        assert report.achieved_level is CertificationLevel.C3_PROOF_ASSEMBLY


def test_stage38_negative_verdicts_are_reachable():
    # The band's headline add: stage 38 previously had ZERO negatives. The
    # broken-table audit lanes and the subgroup/hom/normal lanes must produce
    # both verdicts.
    expectations = {
        "38.2": lambda a: a.startswith("fails:"),
        "38.3": lambda a: a.startswith("fails:"),
        "38.4": lambda a: a.startswith("fails:"),
        # 2026-07-20 CollapseFix: the classification lanes now carry a companion
        # deliverable suffix (e.g. 'not_subgroup;|H|=2,n=6') so the answer varies
        # per seed and is not a verbatim question substring; match the verdict.
        "38.9": lambda a: a.startswith("not_subgroup"),
        "38.13": lambda a: a.startswith("not_homomorphism"),
        "38.15": lambda a: a.startswith("not_normal"),
    }
    for stage, is_negative in expectations.items():
        generator = _gen(stage)
        answers = [generator.generate(_rng=random.Random(seed)).answer for seed in range(200)]
        negatives = sum(1 for a in answers if is_negative(a))
        positives = len(answers) - negatives
        assert negatives >= 20, (stage, "too few negatives", negatives)
        assert positives >= 20, (stage, "too few positives", positives)


def test_stage39_field_and_domain_sample_both_verdicts():
    for stage, pos in (("39.6", "field"), ("39.7", "domain")):
        answers = [_gen(stage).generate(_rng=random.Random(seed)).answer for seed in range(200)]
        assert sum(1 for a in answers if a == pos) >= 20, (stage, "too few positives")
        assert sum(1 for a in answers if a.startswith("not_")) >= 20, (stage, "too few negatives")


def test_stage40_replaces_proof_assembled_constant():
    # No stage-40 substage may answer the old constant liturgy.
    for stage in STAGE40:
        answers = {_gen(stage).generate(_rng=random.Random(seed)).answer for seed in range(60)}
        assert "proof assembled" not in answers, (stage, answers)
        assert len(answers) >= 2, (stage, answers)


def test_abstract_algebra_tamper_refutes_wrong_answers():
    for index, stage in enumerate(ALL_STAGES, start=1):
        generator = _gen(stage)
        for seed in range(8):
            problem = generator.generate(_rng=random.Random(7000 + index * 11 + seed))
            wrong = problem.answer + "X" if not problem.answer.lstrip("-").isdigit() else str(int(problem.answer) + 1)
            tampered = replace(problem, answer=wrong, symbolic_answer=wrong)
            report = build_certification_report(tampered, policy="olympiad_certified", use_z3=False)
            assert not report.accepted, (stage, problem.answer, "->", wrong)
            assert any(c.status.value == "refuted" for c in report.checks), (stage, report.checks)


def test_abstract_algebra_is_deterministic():
    for index, stage in enumerate(ALL_STAGES, start=1):
        generator = _gen(stage)
        for seed in range(20):
            a = generator.generate(_rng=random.Random(seed))
            b = generator.generate(_rng=random.Random(seed))
            assert a.question_template == b.question_template, stage
            assert tuple(s.content for s in a.steps) == tuple(s.content for s in b.steps), stage
            assert a.answer == b.answer and a.cert_payload == b.cert_payload, stage
