"""Tests for the paired view renderers (item 4) and native word-problem IR
emission. Every claim the exporter relies on is asserted here:

- view text format is IDENTICAL to ProblemFormatter's structured mode;
- NATURAL_ALT refuses a non-identical IR;
- the explanation view contains only executor-derived numbers;
- the DIRECT view carries no scratch section;
- build_ir_problem is deterministic and certifies (primary + alt, fuzz);
- alt surfaces share the primary's semantic signature.
"""

from __future__ import annotations

import random
import re
from fractions import Fraction

import pytest

from olympiad_data.core.tokens import TokenConfig
from olympiad_data.generators.word_problems import _IR_FAMILIES, build_ir_problem
from olympiad_data.ir import (
    Fact,
    IRRecord,
    Provenance,
    ProvenanceKind,
    Relation,
    certify_ir,
    derive_proof_steps,
    execute_record,
    format_number,
)
from olympiad_data.ir.views import (
    ViewKind,
    render_explanation,
    render_formal_question,
    render_view,
    render_views,
)

_TOKENS = TokenConfig()


def _sample_record() -> IRRecord:
    question = "April made 48 clips. May made half as many. How many in total?"
    rec = IRRecord(
        problem_id="views-sample",
        natural_question=question,
        facts=(
            Fact(
                name="april_clips",
                value=Fraction(48),
                unit="clips",
                provenance=Provenance(
                    ProvenanceKind.QUESTION_SPAN,
                    question.index("48"),
                    question.index("48") + 2,
                    "48",
                ),
            ),
        ),
        relations=(
            Relation("may_clips", "april_clips ÷ 2"),
            Relation("total_clips", "april_clips + may_clips"),
        ),
        query="total_clips",
        proof_steps=(),
        answer="72",
    )
    from dataclasses import replace

    return replace(rec, proof_steps=derive_proof_steps(rec))


class TestViewFormatIdentity:
    def test_natural_view_matches_problem_formatter(self):
        """The assembled doc text must be byte-identical to what the real
        training formatter produces for the same question/steps/answer —
        this is the anti-drift lock between views.py and formatter.py."""
        from olympiad_data.core.formatter import ProblemFormatter
        from olympiad_data.core.types import SpunProblem
        from olympiad_data.generators.base import (
            Domain,
            Problem,
            ReasoningStep,
        )
        from olympiad_data.ir.render import render_trace

        rec = _sample_record()
        doc = render_view(rec, ViewKind.NATURAL)

        steps = tuple(
            ReasoningStep(content=line) for line in render_trace(rec).splitlines()
        )
        problem = Problem(
            question_template=rec.natural_question,
            steps=steps,
            answer=rec.answer,
            stage="2.95",
            domain=Domain.ALGEBRA,
            problem_type="views_test",
            difficulty=1.0,
        )
        spun = SpunProblem(
            question=rec.natural_question,
            steps=steps,
            answer=rec.answer,
            original=problem,
        )
        formatted = ProblemFormatter(format_mode="structured").format(spun)
        assert doc.text == formatted.text

    def test_direct_view_has_no_scratch_section(self):
        doc = render_view(_sample_record(), ViewKind.DIRECT)
        assert _TOKENS.scratch_start not in doc.text
        assert _TOKENS.scratch_end not in doc.text
        assert f"{_TOKENS.answer_start}\n72\n{_TOKENS.answer_end}" in doc.text

    def test_explanation_prose_is_outside_scratch_markers(self):
        doc = render_view(_sample_record(), ViewKind.EXPLANATION)
        assert _TOKENS.scratch_start not in doc.text
        assert "So the answer is 72." in doc.text

    def test_formal_view_question_is_ir_header(self):
        rec = _sample_record()
        doc = render_view(rec, ViewKind.FORMAL)
        assert doc.question == render_formal_question(rec)
        assert doc.question.startswith("given: april_clips = 48 clips")
        assert doc.question.endswith("goal: total_clips")
        # compute tail + answer line inside the scratch
        assert "<|0|> 48 ÷ 2 = 24" in doc.text
        assert "answer: 72" in doc.text


class TestExplanationIsProofDerived:
    def test_every_number_comes_from_facts_or_executor(self):
        rec = _sample_record()
        result = execute_record(rec)
        allowed = {format_number(f.value) for f in rec.facts}
        allowed |= {format_number(s.value) for s in result.steps}
        allowed |= {str(int(f.value)) for f in rec.facts if f.value.denominator == 1}
        # relation literals appear inside expressions (e.g. the ÷ 2)
        for rel in rec.relations:
            allowed |= set(re.findall(r"\d[\d,]*(?:\.\d+)?", rel.expression))
        explanation = render_explanation(rec)
        for num in re.findall(r"\d[\d,]*(?:\.\d+)?", explanation):
            assert num in allowed, f"explanation invented number {num!r}"

    def test_unexecutable_record_raises(self):
        from dataclasses import replace

        from olympiad_data.ir.executor import IRExecutionError

        rec = _sample_record()
        bad = replace(
            rec, relations=(Relation("total_clips", "missing_name + 1"),)
        )
        with pytest.raises(IRExecutionError):
            render_explanation(bad)


class TestNaturalAlt:
    def test_alt_requires_identical_ir(self):
        rec = _sample_record()
        from dataclasses import replace

        other = replace(
            rec,
            relations=(
                Relation("may_clips", "april_clips ÷ 2"),
                Relation("total_clips", "april_clips + may_clips + 0"),
            ),
        )
        other = replace(other, proof_steps=derive_proof_steps(other))
        with pytest.raises(ValueError, match="semantic signatures differ"):
            render_view(rec, ViewKind.NATURAL_ALT, alt_record=other)

    def test_alt_requires_record(self):
        with pytest.raises(ValueError, match="requires alt_record"):
            render_view(_sample_record(), ViewKind.NATURAL_ALT)


class TestRenderViews:
    def test_full_set_with_alt(self):
        rec = _sample_record()
        from dataclasses import replace

        alt_q = "May made half of April's 48 clips. How many clips in total?"
        alt = replace(
            rec,
            natural_question=alt_q,
            facts=(
                replace(
                    rec.facts[0],
                    provenance=Provenance(
                        ProvenanceKind.QUESTION_SPAN,
                        alt_q.index("48"),
                        alt_q.index("48") + 2,
                        "48",
                    ),
                ),
            ),
        )
        docs = render_views(rec, alt_record=alt)
        kinds = [d.view for d in docs]
        assert kinds == [
            ViewKind.NATURAL,
            ViewKind.NATURAL_ALT,
            ViewKind.EXPLANATION,
            ViewKind.FORMAL,
            ViewKind.DIRECT,
        ]
        assert all(d.answer == "72" for d in docs)

    def test_without_alt_gives_four_views(self):
        docs = render_views(_sample_record())
        assert len(docs) == 4
        assert ViewKind.NATURAL_ALT not in {d.view for d in docs}


class TestWordProblemIREmission:
    def test_deterministic_in_seed(self):
        a = build_ir_problem(random.Random(1234), "wp-det")
        b = build_ir_problem(random.Random(1234), "wp-det")
        assert a.family == b.family
        assert a.record == b.record
        assert a.alt == b.alt

    def test_alt_shares_semantic_signature(self):
        for seed in range(50):
            surf = build_ir_problem(random.Random(seed), f"wp{seed}")
            assert surf.alt is not None
            assert (
                surf.alt.semantic_signature() == surf.record.semantic_signature()
            ), surf.family
            assert surf.alt.natural_question != surf.record.natural_question

    def test_fuzz_all_families_certify(self):
        """300 seeded samples: primary AND alt surfaces must certify through
        the full validator battery, and every family must appear."""
        seen = set()
        for seed in range(300):
            surf = build_ir_problem(random.Random(seed), f"wp{seed}")
            seen.add(surf.family)
            rep = certify_ir(surf.record)
            assert rep.accepted, (
                surf.family,
                [c.reason for c in rep.failed_checks],
            )
            rep_alt = certify_ir(surf.alt)
            assert rep_alt.accepted, (
                surf.family,
                [c.reason for c in rep_alt.failed_checks],
            )
        assert seen == set(_IR_FAMILIES), f"families never sampled: {set(_IR_FAMILIES) - seen}"

    def test_explicit_family_selection(self):
        surf = build_ir_problem(random.Random(0), "wp-x", family="rate_duration")
        assert surf.family == "rate_duration"
        assert surf.record.relation_targets() == ("months", "total")
        with pytest.raises(ValueError, match="unknown IR family"):
            build_ir_problem(random.Random(0), "wp-x", family="nope")

    def test_answers_come_from_executor(self):
        for seed in range(50):
            surf = build_ir_problem(random.Random(seed), f"wp{seed}")
            result = execute_record(surf.record)
            assert result.ok
            assert surf.record.answer == format_number(result.answer_value)
            assert surf.record.proof_steps == tuple(
                s.numeric_line for s in result.steps
            )
