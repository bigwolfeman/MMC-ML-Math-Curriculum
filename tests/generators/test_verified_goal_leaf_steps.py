"""Every leaf op emitted by the 58-62 builders must render to real steps.

Background: stages 58-62 used to emit a trace whose body was byte-identical
across every sample -- only `given:` and `answer:` varied -- because
`generate_reasoning()` returned `()` and the builders' computed `leaves` record
went only to `cert_payload`. This module is the gate that keeps that from
regressing: an op with no renderer contributes no derivation lines, so the stage
silently reverts to a magic jump. Failing here means some stage is unlearnable.
"""
from __future__ import annotations

import collections
import random

import pytest

import olympiad_data.generators  # noqa: F401  registers every generator
from olympiad_data.generators import verified_goal as vg
from olympiad_data.generators.registry import GeneratorRegistry
from olympiad_data.generators.verified_goal_leaf_steps import (
    _LEAF_RENDERERS,
    leaf_coverage_report,
    render_leaf_groups,
    render_leaves,
)
from olympiad_data.traces.strategy import verify_strategy_trace

_SEEDS = range(8)


def _observed_ops() -> collections.Counter:
    """Every leaf op the builders actually emit, across stages/cases/seeds."""
    seen: collections.Counter = collections.Counter()
    for spec in vg._specs():
        for case in vg._CASE_TYPES:
            for seed in _SEEDS:
                try:
                    built = vg._build(spec.stage, spec.title, case, random.Random(seed))
                except Exception:
                    continue
                for leaf in built.leaves:
                    seen[str(leaf.get("op"))] += 1
    return seen


def test_every_emitted_leaf_op_has_a_renderer():
    observed = _observed_ops()
    assert observed, "no leaves observed - the census itself is broken"
    missing = sorted(op for op in observed if op not in _LEAF_RENDERERS)
    assert not missing, leaf_coverage_report(observed)


def test_rendered_leaf_steps_are_pure_notation():
    """No English words in derivation lines (per generators/CLAUDE.md)."""
    banned = (
        " the ", " and ", " with ", " from ", " then ", " where ", " for all ",
        "because", "therefore", "we ", "note that", "since ", " mod ", " gcd ",
        " lcm ", " sum ", " min ", " max ", " none ",
    )
    for spec in vg._specs():
        for case in vg._CASE_TYPES:
            try:
                built = vg._build(spec.stage, spec.title, case, random.Random(0))
            except Exception:
                continue
            for line in render_leaves(built.leaves):
                low = f" {line.lower()} "
                for word in banned:
                    assert word not in low, f"{spec.stage}: prose in trace line: {line!r}"


def test_no_ascii_hyphen_in_rendered_leaf_lines():
    """One minus glyph. Mixing U+2212 and ASCII '-' is two tokens for one concept."""
    for spec in vg._specs():
        for seed in _SEEDS:
            try:
                built = vg._build(spec.stage, spec.title, "standard", random.Random(seed))
            except Exception:
                continue
            for line in render_leaves(built.leaves):
                body = line.partition(":")[2]
                assert "-" not in body, f"{spec.stage}: ASCII hyphen in {line!r}"


def test_leaf_traces_stay_valid_on_every_supported_case():
    """Traces still validate, on every case each stage actually supports.

    Ask each generator for its own `problem_types` rather than assuming a case
    vocabulary, and require a real number of validations, so this cannot pass
    vacuously by skipping everything.
    """
    checked = 0
    for spec in vg._specs():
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

    For any stage whose leaf ops are fully rendered, the trace body must differ
    across seeds. A constant body means the answer is an unexplained jump.
    """
    offenders = []
    for spec in vg._specs():
        bodies = set()
        fully_rendered = True
        for seed in _SEEDS:
            try:
                built = vg._build(spec.stage, spec.title, "standard", random.Random(seed))
            except Exception:
                continue
            if any(str(l.get("op")) not in _LEAF_RENDERERS for l in built.leaves):
                fully_rendered = False
                break
            bodies.add(render_leaves(built.leaves))
        if fully_rendered and len(bodies) <= 1:
            offenders.append(spec.stage)
    assert not offenders, f"constant derivation body (magic jump) in: {offenders}"


def test_every_leaf_gets_its_own_group():
    """`render_leaf_groups` must stay aligned 1:1 with the leaves it was given.

    `generate()` zips the two together to interleave each leaf's work with its
    own `prove_leaf:` marker; a length mismatch would silently attach one leaf's
    derivation to another leaf's claim.
    """
    for spec in vg._specs():
        for seed in (0, 3):
            try:
                built = vg._build(spec.stage, spec.title, "standard", random.Random(seed))
            except Exception:
                continue
            groups = render_leaf_groups(built.leaves)
            assert len(groups) == len(built.leaves), spec.stage


def test_assembly_stages_expose_the_handoff():
    """A leaf consuming a previous leaf must say so in the trace.

    Otherwise the dependent value appears from nowhere, which is the same magic
    jump one level down.
    """
    seen_handoff = False
    for spec in vg._specs():
        for seed in _SEEDS:
            try:
                built = vg._build(spec.stage, spec.title, "standard", random.Random(seed))
            except Exception:
                continue
            has_ref = any(
                isinstance(v, dict) and "$ref" in v
                for leaf in built.leaves
                for v in (leaf.get("args") or {}).values()
            )
            if not has_ref:
                continue
            if any(str(l.get("op")) not in _LEAF_RENDERERS for l in built.leaves):
                continue
            lines = render_leaves(built.leaves)
            assert any(line.startswith("use: ") for line in lines), (
                f"{spec.stage}: leaf consumes a previous leaf with no handoff line"
            )
            seen_handoff = True
    assert seen_handoff, "no ref-consuming stage was exercised - census broken"
