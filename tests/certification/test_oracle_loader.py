import pytest

import olympiad_data.certification.oracles as oracle_loader
from olympiad_data.certification.oracles import run_domain_oracles
from olympiad_data.generators.base import Domain, Problem, ReasoningStep
from olympiad_data.traces.strategy import verify_strategy_trace


def _problem() -> Problem:
    return Problem(
        question_template="fixture",
        steps=(
            ReasoningStep("given: value=1"),
            ReasoningStep("goal: certify fixture"),
            ReasoningStep("signals: fixture"),
            ReasoningStep("recognize: strategy=algebra_leaf_verification, cue=fixture"),
            ReasoningStep("check: fixture"),
        ),
        answer="1",
        stage=12,
        domain=Domain.ALGEBRA,
        problem_type="oracle_loader_fixture",
        difficulty=1.0,
    )


def test_oracle_loader_does_not_swallow_broken_installed_module(monkeypatch):
    real_import_module = oracle_loader.import_module

    def fake_find_spec(module_name):
        if module_name == "olympiad_data.certification.oracles.algebra":
            return object()
        if module_name.startswith("olympiad_data.certification.oracles."):
            return None
        return oracle_loader.util.find_spec(module_name)

    def fake_import_module(module_name):
        if module_name == "olympiad_data.certification.oracles.algebra":
            raise ImportError("broken oracle dependency")
        return real_import_module(module_name)

    monkeypatch.setattr(oracle_loader.util, "find_spec", fake_find_spec)
    monkeypatch.setattr(oracle_loader, "import_module", fake_import_module)

    problem = _problem()
    trace_report = verify_strategy_trace(problem.steps)

    with pytest.raises(ImportError, match="broken oracle dependency"):
        run_domain_oracles(problem, trace_report)
