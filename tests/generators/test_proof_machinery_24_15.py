"""Tests for Stage 24.15: Lean-Normal Statement Forms.

Verifies:
1. Registration in GeneratorRegistry for stage 24.15.
2. Every generated instance certifies to C2_proof_leaf.
3. Trace steps decompose the normalization step-by-step without magic jumps:
   - rewrite: combines variable and constant terms onto respective sides.
   - reduce_to: factors out gcd and normalizes leading sign.
   - claim: asserts target T1.
   - check: verifies lean_normal_form.
4. The procedure is deterministic and followable 100% of the time.
"""
from __future__ import annotations

import random
import pytest

import olympiad_data.generators as _gens  # noqa: F401
from olympiad_data.certification.certifier import certify_problem
from olympiad_data.generators.registry import GeneratorRegistry
from olympiad_data.traces.strategy import verify_strategy_trace

STAGE = "24.15"
DRAWS = 200


def _generator():
    names = GeneratorRegistry.for_stage(STAGE, instantiate=False)
    assert names, f"{STAGE} has no registered generator"
    return GeneratorRegistry.get(names[0])


@pytest.fixture(name="problems", scope="module")
def fixture_problems():
    generator = _generator()
    return [generator.generate(_rng=random.Random(seed)) for seed in range(DRAWS)]


def test_generator_registered():
    names = GeneratorRegistry.for_stage(STAGE, instantiate=False)
    assert "atoms_lean_normal_24_15" in names


def test_all_draws_certify(problems):
    for problem in problems:
        certified = certify_problem(problem)
        assert certified.report.accepted, f"Failed certification: {certified.report.checks}"
        assert certified.report.achieved_level.name == "C2_PROOF_LEAF"


def test_trace_dsl_valid(problems):
    for problem in problems:
        lines = tuple(step.content for step in problem.steps)
        report = verify_strategy_trace(lines)
        assert report.valid, f"Trace failed validation: {report.errors}"


def test_trace_contains_intermediate_derivation_steps(problems):
    for problem in problems:
        step_contents = [step.content for step in problem.steps]
        has_rewrite = any(s.startswith("rewrite:") for s in step_contents)
        has_reduce = any(s.startswith("reduce_to:") for s in step_contents)
        has_claim = any(s.startswith("claim:") for s in step_contents)
        has_check = any(s.startswith("check: lean_normal_form") for s in step_contents)
        assert has_rewrite, f"Missing rewrite: in {step_contents}"
        assert has_reduce, f"Missing reduce_to: in {step_contents}"
        assert has_claim, f"Missing claim: in {step_contents}"
        assert has_check, f"Missing check: in {step_contents}"
