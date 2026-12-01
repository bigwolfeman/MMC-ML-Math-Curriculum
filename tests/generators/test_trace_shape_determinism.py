"""The trace-shape determinism detector must fire on the defect it targets.

`scripts/audit_trace_shape.py` exists to catch the one failure the rest of our
harnesses are blind to: a stage whose trace SHAPE varies without the question
accounting for the variation. Per the pretraining contract, that puts two
different tokens at the same position across draws and makes the stage
unlearnable no matter how correct every individual trace is.

A detector nobody has seen fail is not evidence of anything. These tests are
the mutation: each builds a synthetic generator with a KNOWN shape property and
asserts the detector's verdict. If the bucketing logic is ever loosened, the
positive cases here stop failing and the tool silently becomes a rubber stamp --
which is exactly how the `generate_reasoning() -> ()` defect survived
certification for months.

The three cases pin the detector's contract precisely, including what it must
NOT flag. A detector that flags legal data-forced branching would be a
false-positive machine and would get ignored, which is the same outcome as
having no detector at all.
"""
from __future__ import annotations

import importlib.util
import random
import sys
from pathlib import Path

import pytest

from olympiad_data.core.types import Domain, Problem, ReasoningStep

_SCRIPT = Path(__file__).resolve().parents[2] / "scripts" / "audit_trace_shape.py"


@pytest.fixture(scope="module")
def audit():
    spec = importlib.util.spec_from_file_location("_audit_trace_shape", _SCRIPT)
    module = importlib.util.module_from_spec(spec)
    sys.modules[spec.name] = module
    spec.loader.exec_module(module)
    return module


def _problem(question: str, verbs: list[str]) -> Problem:
    return Problem(
        question_template=question,
        steps=tuple(
            ReasoningStep(content=f"{v}: x=1", operation=v) for v in verbs
        ),
        answer="1",
        stage=12,
        domain=Domain.ARITHMETIC,
        problem_type="synthetic_fixture",
        difficulty=0.5,
    )


class _FakeGenerator:
    """Generates a problem whose shape is controlled by the test."""

    def __init__(self, fn):
        self._fn = fn

    def generate(self, _rng=None):
        return self._fn(_rng)


def _assert_really_ran(result, draws: int) -> None:
    """No test here may pass on zero data.

    `audit_stage` swallows generator exceptions into an `errors` count, so an
    assertion like `assert not result["hard"]` succeeds VACUOUSLY when every
    draw raised. That is not hypothetical -- it happened on the first run of
    this file: a `Problem(stage=99)` validation error made every draw fail and
    the data-forced test reported green against a generator that never produced
    a single problem. Every test calls this.
    """
    assert result["errors"] == 0, (
        f"{result['errors']}/{draws} draws raised; any 'no violation' verdict "
        f"below would be vacuous"
    )
    assert result["draws"] == draws


def _install(monkeypatch, audit, fn):
    generator = _FakeGenerator(fn)
    monkeypatch.setattr(
        audit.GeneratorRegistry, "for_stage",
        staticmethod(lambda stage, instantiate=False: ["fake"]),
    )
    monkeypatch.setattr(
        audit.GeneratorRegistry, "get", staticmethod(lambda name: generator)
    )


def test_hidden_branch_is_a_tier1_violation(monkeypatch, audit):
    """Identical question, RNG-chosen shape -> must be a HARD violation.

    This is the 27.4 defect in its purest form: the generator makes a choice the
    question does not disclose. Identical question text means the shape
    difference cannot have come from the data, so it came from the draw.
    """
    def fn(rng):
        verbs = ["given", "goal", "eval", "answer"]
        if rng.random() < 0.5:          # the undisclosed bit
            verbs.insert(2, "case")
        return _problem("Constant question with no data", verbs)

    _install(monkeypatch, audit, fn)
    result = audit.audit_stage("99.1", draws=40)
    _assert_really_ran(result, 40)

    assert result["hard"], (
        "detector did NOT flag a generator that emits two trace shapes for one "
        "byte-identical question -- this is the exact defect it exists to catch"
    )
    assert result["shapes"] == 2


def test_deterministic_shape_is_clean(monkeypatch, audit):
    """Constant question, constant shape -> no finding at either tier.

    Guards against the opposite failure: a detector that flags everything is
    worth nothing. Values still vary here; only the verb sequence is fixed.
    """
    def fn(rng):
        return _problem(
            f"Compute {rng.randint(1, 999)}", ["given", "goal", "eval", "answer"]
        )

    _install(monkeypatch, audit, fn)
    result = audit.audit_stage("99.2", draws=40)
    _assert_really_ran(result, 40)

    assert not result["hard"], f"false positive at Tier 1: {result['hard']}"
    assert not result["soft"], f"false positive at Tier 2: {result['soft']}"
    assert result["shapes"] == 1


def test_data_forced_branch_is_not_a_tier1_violation(monkeypatch, audit):
    """A branch the question DISCLOSES is legal and must not be a hard hit.

    Deterministic dead-ends and data-forced case splits are deliberate design in
    ~4.2% of the corpus. The question here states which regime it is in, so the
    shape is still a function of the question -- contract satisfied. It may
    surface on the Tier 2 worklist for review; it must never be Tier 1.
    """
    def fn(rng):
        n = rng.randint(1, 20)
        verbs = ["given", "goal", "eval", "answer"]
        if n % 2 == 0:
            verbs.insert(3, "case")
        return _problem(f"Given n={n}, classify by parity", verbs)

    _install(monkeypatch, audit, fn)
    result = audit.audit_stage("99.3", draws=40)
    _assert_really_ran(result, 40)

    assert not result["hard"], (
        "flagged a legal data-forced branch as a hard violation; the question "
        f"states n, so the shape IS a function of the question: {result['hard']}"
    )


def test_verb_sequence_ignores_payloads(audit):
    """Shape is verbs only. Payload variation is the half of the contract we WANT.

    If payloads counted, every healthy stage would look like a violation --
    values are supposed to differ across draws.
    """
    a = _problem("q", ["given", "eval", "answer"])
    b = Problem(
        question_template="q",
        steps=(
            ReasoningStep(content="given: totally=different", operation="given"),
            ReasoningStep(content="eval: 9999=9999", operation="eval"),
            ReasoningStep(content="answer: 42", operation="answer"),
        ),
        answer="42",
        stage=12,
        domain=Domain.ARITHMETIC,
        problem_type="synthetic_fixture",
        difficulty=0.5,
    )
    assert audit._verb_sequence(a) == audit._verb_sequence(b)


def test_skeleton_masks_numerals_including_unicode_minus(audit):
    """Tier 2 bucketing must join draws that differ only in their numbers.

    U+2212 is included because the trace renderers emit it while generator
    strings carry ASCII -- the exact split that made `gen_em` understate
    accuracy on 46 stages until the 2026-07-25 `fold_dashes` fix.
    """
    assert audit._skeleton("Compute 12 and 7") == audit._skeleton("Compute 5 and 913")
    assert audit._skeleton("value −4") == audit._skeleton("value 27")
    assert audit._skeleton("Compute 1,024") == audit._skeleton("Compute 8")
    # Different PHRASING must stay in different buckets -- wording is disclosure.
    assert audit._skeleton("Use the scale test on 5") != audit._skeleton(
        "Factor by conjugate on 5"
    )
