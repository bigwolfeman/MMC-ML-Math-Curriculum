from __future__ import annotations

from pathlib import Path

import pytest
import torch

from olympiad_data.rl.preflight import preflight_rollout_tokenization
from olympiad_data.rl.rollout import ScriptedPolicyRuntime
from olympiad_data.rl.run_config import RLRunBundle, RLRunConfig, RLRunCounts
from olympiad_data.rl.selection import (
    FixedRolloutTaskSelection,
    RLExperimentSelection,
    SelectionRef,
    SourceSelection,
)


class FailingTokenizer:
    def __call__(self, text: str, *, return_tensors: str):
        assert return_tensors == "pt"
        if "badtoken" in text:
            raise RuntimeError("OOV badtoken")
        pieces = text.split() or ["empty"]
        return {"input_ids": torch.ones((1, len(pieces)), dtype=torch.long)}


class TokenRuntime:
    tokenizer = FailingTokenizer()


def _bundle(problem: str = "Compute 2 + 2.") -> RLRunBundle:
    selection = RLExperimentSelection(
        schema_version=1,
        name="preflight_fixture",
        rollout=SelectionRef(id="direct_answer_reward_v1"),
        loss=SelectionRef(id="grpo_reflection_credit_v1"),
        telemetry=SelectionRef(id="basic_rollout_health_v1"),
        source=SourceSelection(
            kind="fixed_tasks",
            require_certification=False,
            certification_policy=None,
            use_z3=False,
            sample_tasks=(
                FixedRolloutTaskSelection(
                    problem=problem,
                    answer="4",
                    stage_id="rl.preflight",
                    problem_type="preflight_fixture",
                ),
            ),
            eval_tasks=(
                FixedRolloutTaskSelection(
                    problem="Compute 3 + 1.",
                    answer="4",
                    stage_id="rl.preflight.eval",
                    problem_type="preflight_fixture_eval",
                ),
            ),
        ),
    )
    config = RLRunConfig(
        schema_version=1,
        name="preflight_run",
        run_id="preflight-run-001",
        selection_ref="preflight_fixture",
        counts=RLRunCounts(sample=1, eval=1),
        output_root="outputs/rl",
    )
    return RLRunBundle(config=config, selection=selection, output_dir=Path(config.output_root) / "preflight-run-001")


def test_tokenization_preflight_counts_public_prompt_surfaces():
    result = preflight_rollout_tokenization(_bundle(), policy_runtime=TokenRuntime())

    assert result.checked_texts >= 4
    assert result.checked_tokens >= result.checked_texts


def test_tokenization_preflight_aborts_on_oov_before_rollout_execution():
    with pytest.raises(RuntimeError, match="badtoken"):
        preflight_rollout_tokenization(_bundle("Compute badtoken."), policy_runtime=TokenRuntime())


def test_tokenization_preflight_requires_real_tokenizer_boundary():
    with pytest.raises(TypeError, match="policy_runtime.tokenizer"):
        preflight_rollout_tokenization(_bundle(), policy_runtime=ScriptedPolicyRuntime({"answer": "answer: 4"}))
