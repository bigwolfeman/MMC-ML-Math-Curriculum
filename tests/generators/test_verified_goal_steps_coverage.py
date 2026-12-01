"""Every `checks` op emitted by the breadth builders must render to real steps.

Background: stages 71-84 used to emit a trace whose body was byte-identical
across every sample -- only `given:` and `answer:` varied -- because
`generate_reasoning()` returned `()` and the builders' computed `checks` record
went only to `cert_payload`. This test is the gate that keeps that from
regressing: an op with no renderer contributes no derivation lines, so the stage
silently reverts to a magic jump. Failing here means some stage is unlearnable.
"""
from __future__ import annotations

import collections
import random

import pytest

import olympiad_data.generators  # noqa: F401  registers every cluster
import olympiad_data.generators.verified_goal_breadth as breadth
from olympiad_data.generators.registry import GeneratorRegistry
from olympiad_data.generators.verified_goal_steps import (
    _RENDERERS,
    coverage_report,
    render_checks,
)
from olympiad_data.traces.strategy import verify_strategy_trace

_CASES = ("standard", "edge", "proof_assembly")
_SEEDS = range(8)


def _observed_ops() -> collections.Counter:
    """Every op the builders actually emit, across stages/cases/seeds."""
    seen: collections.Counter = collections.Counter()
    for root, builder in sorted(breadth._DATA_BUILDERS.items()):
        for spec in breadth._specs_for_root(root):
            for case in _CASES:
                for seed in _SEEDS:
                    try:
                        _, _, data = builder(spec.stage, spec.title, case, random.Random(seed))
                    except Exception:
                        continue
                    for check in data.get("checks", ()):
                        seen[str(check.get("op"))] += 1
    return seen


def test_every_emitted_check_op_has_a_renderer():
    observed = _observed_ops()
    assert observed, "no checks observed - the census itself is broken"
    missing = sorted(op for op in observed if op not in _RENDERERS)
    assert not missing, coverage_report(observed)


def test_rendered_steps_are_pure_notation():
    """No English words in derivation lines (per generators/CLAUDE.md).

    Allowed: the DSL prefix itself, math symbols, LaTeX commands, and the
    short symbolic identifiers the corpus already uses (a_n, L, N, eps...).
    """
    banned = (
        " the ", " and ", " with ", " from ", " then ", " where ", " for all ",
        "because", "therefore", "we ", "note that", "since ",
    )
    for root, builder in sorted(breadth._DATA_BUILDERS.items()):
        for spec in breadth._specs_for_root(root):
            _, _, data = builder(spec.stage, spec.title, "standard", random.Random(0))
            for line in render_checks(data.get("checks")):
                low = f" {line.lower()} "
                for word in banned:
                    assert word not in low, f"{spec.stage}: prose in trace line: {line!r}"


def test_no_ascii_hyphen_minus_in_rendered_lines():
    """One minus glyph. Mixing U+2212 and ASCII '-' is two tokens for one concept."""
    for root, builder in sorted(breadth._DATA_BUILDERS.items()):
        for spec in breadth._specs_for_root(root):
            for seed in _SEEDS:
                _, _, data = builder(spec.stage, spec.title, "standard", random.Random(seed))
                for line in render_checks(data.get("checks")):
                    body = line.partition(":")[2]
                    assert "-" not in body, f"{spec.stage}: ASCII hyphen in {line!r}"


def test_breadth_traces_stay_valid_and_derive():
    """Traces still validate, on every case each stage actually supports.

    Earlier this test parametrized over a hardcoded ("standard", "edge",
    "proof_assembly") and swallowed `ValueError` for unsupported cases. Most of
    these generators declare `standard/zero/one/boundary/wide/reject` instead,
    so two of the three parameters silently asserted *nothing*. Ask each
    generator for its own `problem_types` and require at least one real check
    per stage, so the test cannot pass vacuously.
    """
    checked = 0
    for root in sorted(breadth._DATA_BUILDERS):
        for spec in breadth._specs_for_root(root):
            try:
                gen = GeneratorRegistry.get(spec.registry)
            except KeyError:
                continue
            cases = list(getattr(gen, "problem_types", ())) or ["standard"]
            stage_checks = 0
            for case in cases:
                for seed in (1, 7):
                    problem = gen.generate(problem_type=case, _rng=random.Random(seed))
                    report = verify_strategy_trace(problem.steps)
                    assert report.valid, (spec.stage, case, report.errors)
                    stage_checks += 1
            assert stage_checks, f"{spec.stage}: no case was actually exercised"
            checked += stage_checks
    assert checked > 500, f"suspiciously few validations ran ({checked})"


def test_rendered_stages_vary_their_trace_body():
    """The regression this whole module exists to prevent.

    For any stage whose ops are fully rendered, the trace body must differ
    across seeds. A constant body means the answer is an unexplained jump.
    """
    offenders = []
    for root, builder in sorted(breadth._DATA_BUILDERS.items()):
        for spec in breadth._specs_for_root(root):
            bodies = set()
            fully_rendered = True
            for seed in _SEEDS:
                try:
                    _, _, data = builder(spec.stage, spec.title, "standard", random.Random(seed))
                except Exception:
                    continue
                checks = data.get("checks") or ()
                if any(str(c.get("op")) not in _RENDERERS for c in checks):
                    fully_rendered = False
                    break
                bodies.add(render_checks(checks))
            if fully_rendered and len(bodies) <= 1:
                offenders.append(spec.stage)
    assert not offenders, f"constant derivation body (magic jump) in: {offenders}"
