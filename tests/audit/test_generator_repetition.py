"""Tests for the read-only generator-repetition audit.

Two layers:

* **Pure detector tests** drive the functions in ``audit.detectors`` directly.
* **Fixture-generator tests** run the real work-unit orchestration against small
  generators built to exhibit one pathology each, plus a clean control, plus the
  *repaired* real Stage 5.5.1 / 5.5.2 generators as a regression guard.

Fixture tests set ``certify=False`` (fixture math is synthetic and would be
rejected by the certifier); the real-generator tests certify.
"""

from __future__ import annotations

import random

import pytest

from olympiad_data.generators.base import Domain, Problem, ProblemGenerator, ReasoningStep

from olympiad_data.audit.detectors import (
    dominant_template,
    find_adjacent_exact_duplicates,
    find_nonadjacent_exact_duplicates,
    find_normalized_duplicates,
    find_semantic_noops,
    normalize_line,
    template_signature,
    unique_ratio,
)
from olympiad_data.audit.generator_repetition import (
    AuditConfig,
    WorkUnit,
    build_work_units,
    run_audit,
    run_work_unit,
)
from olympiad_data.audit.reporting import finding_to_dict


# --------------------------------------------------------------------------- #
# Pure detector tests
# --------------------------------------------------------------------------- #


def test_normalize_line_strips_wrappers_and_whitespace():
    assert normalize_line("<|3|>  $x  = 5$ ") == "x = 5"
    assert normalize_line(r"\(a+b\)") == "a+b"
    assert normalize_line("$x = 5$") == normalize_line("x = 5")


def test_find_adjacent_exact_duplicates():
    assert find_adjacent_exact_duplicates(["A", "A", "B"]) == [(0, 1)]
    assert find_adjacent_exact_duplicates(["A", "B", "A"]) == []


def test_find_nonadjacent_exact_duplicates_excludes_adjacent():
    assert find_nonadjacent_exact_duplicates(["A", "B", "C", "A"]) == [(0, 3)]
    # adjacent repeat must NOT be reported here
    assert find_nonadjacent_exact_duplicates(["A", "A", "B"]) == []


def test_find_normalized_duplicates_excludes_byte_identical():
    # byte-identical -> not a normalized-only duplicate
    assert find_normalized_duplicates(["x = 5", "x = 5"]) == []
    # equal only after wrapper/whitespace stripping -> reported
    out = find_normalized_duplicates(["$x = 5$", "y", "x = 5"])
    assert out == [(0, 2, "nonadjacent")]


def test_find_semantic_noops():
    kinds = dict(
        (idx, kind)
        for idx, kind in find_semantic_noops(["a + 0 = a", "b × 1 = b", "c ÷ 1", "d − 0"])
    )
    assert kinds[0] == "add_zero"
    assert kinds[1] == "mul_one"
    assert kinds[2] == "div_one"
    assert kinds[3] == "sub_zero"
    # +10 / ×10 must not be flagged as identity operations
    assert find_semantic_noops(["a + 10 = b", "c × 10 = d"]) == []


def test_restate_unchanged_is_a_noop():
    kinds = [kind for _, kind in find_semantic_noops(["x = 5", "x = 5"])]
    assert "restate_unchanged" in kinds


def test_unique_ratio_and_dominant_template():
    assert unique_ratio(["a", "a", "b", "c"]) == 0.75
    assert unique_ratio([]) == 0.0
    sig, count, frac = dominant_template(["a", "a", "b"])
    assert sig == "a" and count == 2 and frac == pytest.approx(2 / 3)


def test_template_signature_masks_digits():
    assert template_signature(["345 + 20 = 365"]) == template_signature(["12 + 8 = 20"])
    assert template_signature(["a + b"]) != template_signature(["a - b"])


# --------------------------------------------------------------------------- #
# Fixture generators (one pathology each)
# --------------------------------------------------------------------------- #


class _BaseFixture(ProblemGenerator):
    _stage = "fixture.1"
    _types = ("fx",)

    @property
    def stage(self):
        return self._stage

    @property
    def domain(self):
        return Domain.ARITHMETIC

    @property
    def problem_types(self):
        return list(self._types)

    def generate_reasoning(self, problem_data):  # unused by fixtures
        return ()

    def _problem(self, question, steps, answer="0", problem_type=None):
        return Problem(
            question_template=question,
            steps=tuple(ReasoningStep(content=c, operation=o) for c, o in steps),
            answer=answer,
            stage=self._stage,
            domain=Domain.ARITHMETIC,
            problem_type=problem_type or self._types[0],
            difficulty=1.0,
        )


class AdjacentDupGen(_BaseFixture):
    def generate(self, problem_type=None, difficulty=0.5, _rng=None, **kw):
        r = _rng or random
        n = r.randint(1, 9999)
        return self._problem(
            f"Q {n}?",
            [(f"${n} + 1$", "a"), (f"${n} + 1$", "b"), (f"${n + 1}$", "c")],
            problem_type=problem_type,
        )


class NonAdjacentDupGen(_BaseFixture):
    def generate(self, problem_type=None, difficulty=0.5, _rng=None, **kw):
        r = _rng or random
        n = r.randint(1, 9999)
        line = f"${n} + 1$"
        return self._problem(
            f"Q {n}?",
            [(line, "a"), (f"${n}$", "b"), (f"${1}$", "c"), (line, "d"), (f"${n + 1}$", "e")],
            problem_type=problem_type,
        )


class WhitespaceDupGen(_BaseFixture):
    def generate(self, problem_type=None, difficulty=0.5, _rng=None, **kw):
        r = _rng or random
        n = r.randint(1, 9999)
        # positions 0 and 2 differ only by $ wrappers + spacing -> normalized dup
        return self._problem(
            f"Q {n}?",
            [(f"$x = {n}$", "a"), (f"${n} + 1$", "b"), (f"x  =  {n}", "c")],
            problem_type=problem_type,
        )


class RepeatedTraceGen(_BaseFixture):
    """Constant output regardless of seed: deterministic, but every trace equal."""

    def generate(self, problem_type=None, difficulty=0.5, _rng=None, **kw):
        return self._problem(
            "Q?",
            [("$1 + 1$", "a"), ("$= 2$", "b")],
            problem_type=problem_type,
        )


class LowDiversityTemplateGen(_BaseFixture):
    """Two templates only; numbers vary -> traces distinct but templates dominate."""

    def generate(self, problem_type=None, difficulty=0.5, _rng=None, **kw):
        r = _rng or random
        n = r.randint(1, 9)
        # 90% of the mass on one template -> dominant_template must fire
        if r.random() < 0.9:
            steps = [(f"${n} + {n}$", "a"), (f"${2 * n}$", "b")]
        else:
            steps = [(f"${n} × {n}$", "a"), (f"${n * n}$", "b")]
        return self._problem(f"Q {n}?", steps, problem_type=problem_type)


class NoOpGen(_BaseFixture):
    def generate(self, problem_type=None, difficulty=0.5, _rng=None, **kw):
        r = _rng or random
        n = r.randint(1, 9999)
        return self._problem(
            f"Q {n}?",
            [(f"${n} + 0$", "a"), (f"${n} × 1$", "b"), (f"${n}$", "c")],
            problem_type=problem_type,
        )


class CleanGen(_BaseFixture):
    """Varied structure AND varied numbers: no dups, no dominant template, no noop."""

    _OPS = (("+", lambda a, b: a + b), ("−", lambda a, b: a - b), ("×", lambda a, b: a * b))

    def generate(self, problem_type=None, difficulty=0.5, _rng=None, **kw):
        r = _rng or random
        sym, fn = r.choice(self._OPS)
        a, b = r.randint(10, 9999), r.randint(10, 9999)
        res = fn(a, b)
        steps = [(f"${a} {sym} {b}$", "setup"), (f"$= {res}$", "result")]
        if r.random() < 0.5:  # vary step count -> vary template signature
            steps.insert(1, (f"$({a} {sym} {b})$", "group"))
        return self._problem(f"Compute {a} {sym} {b}", steps, answer=str(res), problem_type=problem_type)


class NonDeterministicGen(_BaseFixture):
    """Ignores the seeded RNG: output depends on a mutable call counter."""

    def __init__(self):
        self._calls = 0

    def generate(self, problem_type=None, difficulty=0.5, _rng=None, **kw):
        self._calls += 1
        return self._problem(
            f"Q {self._calls}?",
            [(f"$v{self._calls}$", "a"), (f"$w{self._calls}$", "b")],
            problem_type=problem_type,
        )


class FixedStepCountGen(_BaseFixture):
    def generate(self, problem_type=None, difficulty=0.5, _rng=None, **kw):
        r = _rng or random
        n = r.randint(1, 9999)
        return self._problem(f"Q {n}?", [(f"${n}$", "only")], problem_type=problem_type)


# --------------------------------------------------------------------------- #
# Fixture-test harness
# --------------------------------------------------------------------------- #

FIXTURE_CFG = AuditConfig(
    seed=99,
    samples_per_problem_type=16,
    mixture_samples_per_generator=16,
    certify=False,
    report_normalized=True,
    report_noops=True,
)


def _unit(name, *, n=16, path="problem_type", ptype="fx", min_steps=1, max_steps=40):
    return WorkUnit(
        stage="fixture.1",
        generator=name,
        requested_type=ptype if path == "problem_type" else None,
        generation_path=path,
        n_samples=n,
        declared_types=("fx",),
        min_steps=min_steps,
        max_steps=max_steps,
        max_digits=None,
        min_digits=None,
    )


def _detectors(findings):
    return {f.detector for f in findings}


def _run(gen, unit=None):
    unit = unit or _unit(type(gen).__name__)
    return run_work_unit(unit, FIXTURE_CFG, gen).findings


# --------------------------------------------------------------------------- #
# Fixture-generator tests (each required case)
# --------------------------------------------------------------------------- #


def test_adjacent_duplicates_are_critical_in_raw_lane():
    findings = _run(AdjacentDupGen())
    hit = [f for f in findings if f.detector == "adjacent_exact_duplicate_line" and f.lane == "raw"]
    assert hit, "adjacent duplicate must be detected"
    assert hit[0].severity == "CRITICAL"
    assert hit[0].repetition_rate == 1.0


def test_nonadjacent_duplicates_detected_without_adjacent():
    findings = _run(NonAdjacentDupGen())
    dets = _detectors(findings)
    assert "nonadjacent_exact_duplicate_line" in dets
    assert "adjacent_exact_duplicate_line" not in dets


def test_whitespace_normalized_duplicates_detected():
    findings = _run(WhitespaceDupGen())
    dets = _detectors(findings)
    assert "normalized_duplicate_line" in dets
    # the two variant lines are NOT byte-identical
    assert "adjacent_exact_duplicate_line" not in dets
    assert "nonadjacent_exact_duplicate_line" not in dets


def test_repeated_full_trace_across_samples_detected():
    findings = _run(RepeatedTraceGen())
    hit = [f for f in findings if f.detector == "repeated_full_trace"]
    assert hit
    assert any(f.severity == "HIGH" for f in hit)
    assert max(f.repetition_rate for f in hit) == 1.0


def test_low_diversity_template_detected():
    findings = _run(LowDiversityTemplateGen())
    hit = [f for f in findings if f.detector == "dominant_template"]
    assert hit
    assert hit[0].repetition_rate > 0.6


def test_intentional_noop_reported_separately_as_info():
    findings = _run(NoOpGen())
    noops = [f for f in findings if f.detector == "semantic_noop"]
    assert noops, "no-ops must be reported"
    assert all(f.severity == "INFO" for f in noops)  # reported, never a bug
    kinds = {f.kind for f in noops}
    assert {"add_zero", "mul_one"} <= kinds


def test_clean_generator_produces_no_findings():
    findings = _run(CleanGen())
    assert findings == [], f"clean generator produced findings: {[f.detector for f in findings]}"


def test_non_deterministic_generator_flagged():
    findings = _run(NonDeterministicGen())
    assert "non_deterministic_generation" in _detectors(findings)
    hit = [f for f in findings if f.detector == "non_deterministic_generation"]
    assert hit[0].severity == "HIGH"


def test_step_count_violation_against_stage_bounds():
    # FixedStepCountGen always emits exactly 1 step; require [3, 5] -> violation
    findings = _run(FixedStepCountGen(), unit=_unit("FixedStepCountGen", min_steps=3, max_steps=5))
    hit = [f for f in findings if f.detector == "step_count_violation"]
    assert hit
    assert hit[0].repetition_rate == 1.0


# --------------------------------------------------------------------------- #
# Stability across repeated runs (and via the injected runner)
# --------------------------------------------------------------------------- #


def _fixture_provider():
    instances = {
        "AdjacentDupGen": AdjacentDupGen(),
        "CleanGen": CleanGen(),
        "NoOpGen": NoOpGen(),
    }
    return instances


def test_stable_results_across_repeated_runs():
    provider = _fixture_provider()
    get = lambda name: provider[name]
    units = [_unit(name) for name in provider]

    findings_a, _ = run_audit(units, FIXTURE_CFG, num_workers=1, get_generator=get)
    # rebuild fresh instances to prove there is no hidden cross-run state
    provider2 = _fixture_provider()
    findings_b, _ = run_audit(units, FIXTURE_CFG, num_workers=1, get_generator=lambda n: provider2[n])

    rows_a = [finding_to_dict(f) for f in findings_a]
    rows_b = [finding_to_dict(f) for f in findings_b]
    assert rows_a == rows_b


# --------------------------------------------------------------------------- #
# Real repaired Stage 5.5.1 / 5.5.2 regression guard + worker-count stability
# --------------------------------------------------------------------------- #

REAL_CFG = AuditConfig(
    seed=20260716,
    samples_per_problem_type=32,
    mixture_samples_per_generator=32,
    certify=True,
    use_z3=True,
    certify_samples_per_surface=6,
)


@pytest.mark.parametrize("stage", ["5.5.1", "5.5.2"])
def test_repaired_stage55_has_no_duplicate_trace_lines(stage):
    import olympiad_data.generators  # noqa: F401

    units = build_work_units([stage], REAL_CFG)
    findings, _ = run_audit(units, REAL_CFG, num_workers=1)
    dup_detectors = {
        "adjacent_exact_duplicate_line",
        "nonadjacent_exact_duplicate_line",
        "normalized_duplicate_line",
    }
    dup_findings = [f for f in findings if f.detector in dup_detectors]
    assert dup_findings == [], (
        f"stage {stage} regressed — duplicate trace lines: "
        f"{[(f.detector, f.requested_type, f.sample_text) for f in dup_findings]}"
    )
    # and no generation/certification failures for the repaired generators
    assert not [f for f in findings if f.detector == "generation_error"]
    assert not [f for f in findings if f.detector == "certification_failure"]


def test_stage55_stable_across_worker_counts():
    import olympiad_data.generators  # noqa: F401

    units = build_work_units(["5.5.1", "5.5.2"], REAL_CFG)
    serial, _ = run_audit(units, REAL_CFG, num_workers=1)
    parallel, _ = run_audit(units, REAL_CFG, num_workers=3)
    assert [finding_to_dict(f) for f in serial] == [finding_to_dict(f) for f in parallel]


def test_compose_production_surface_smoke():
    from pathlib import Path

    from olympiad_data.audit.generator_repetition import compose_production_surface

    repo = Path(__file__).resolve().parents[2]
    stages, exclusions = compose_production_surface(
        repo / "configs/curriculum/stage1_joint_then_full.yaml", repo / "configs"
    )
    assert len(stages) > 100
    assert exclusions.production_stage_count == len(stages)
    assert exclusions.deprecated_stages, "expected some deprecated stages reported"
    # Bands 24-27 graduated out of "reserved" (they have generators now and are
    # trained via stage17_24_proof_bundled.yaml), so reserved is legitimately
    # empty. Band 57 is retired -- generators exist, deliberately unscheduled --
    # and the audit must still surface that, otherwise "generator exists but is
    # never trained" becomes invisible.
    assert exclusions.retired_parent_stages, "expected retired parent stages reported"
    assert "57" in exclusions.retired_parent_stages
    # The retirement must be observable in the data, not just asserted in a
    # config comment: every 57.x generator is registered yet absent from
    # production.
    band57 = [
        stage
        for stage in exclusions.registered_not_in_production
        if stage.split(".", 1)[0] == "57"
    ]
    assert len(band57) == 7, band57
