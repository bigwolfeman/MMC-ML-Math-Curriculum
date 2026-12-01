from __future__ import annotations

from dataclasses import replace

import pytest
import torch

from olympiad_data.rl.loss import build_grpo_rollout_batch
from olympiad_data.rl.schema import (
    CreditEvent,
    CreditMask,
    PhaseExecutionRecord,
    PhaseKind,
    PhaseStatus,
    RolloutRecord,
    SourceProvenance,
    TerminalStatus,
    TokenLogprobTrace,
    TokenSpan,
)
from olympiad_data.rl.trainer import (
    build_rl_trainer,
    RLTrainingConfig,
    compute_selected_token_logprobs,
    old_logprobs_from_records,
    run_rl_optimizer_step,
)


class TinyTokenizer:
    bos_token_id = 1


class TinyPolicy(torch.nn.Module):
    def __init__(self, vocab_size: int = 16):
        super().__init__()
        self.transition_logits = torch.nn.Embedding(vocab_size, vocab_size)
        torch.nn.init.zeros_(self.transition_logits.weight)
        with torch.no_grad():
            self.transition_logits.weight[2, 4] = 1.0
            self.transition_logits.weight[4, 5] = -0.5
            self.transition_logits.weight[3, 6] = -0.25
            self.transition_logits.weight[6, 7] = 0.75

    def forward(self, input_ids: torch.Tensor) -> dict[str, torch.Tensor]:
        return {"logits": self.transition_logits(input_ids)}


def _record(
    rollout_id: str,
    reward: float,
    *,
    prompt_tokens: tuple[int, ...],
    completion_tokens: tuple[int, int],
) -> tuple[
    RolloutRecord,
    dict[tuple[str, str], tuple[int, ...]],
    dict[tuple[str, str], tuple[int, int]],
]:
    span = TokenSpan(policy="solver", phase="attempt", start=0, end=2)
    record = RolloutRecord(
        rollout_id=rollout_id,
        recipe_id="rl.fixture",
        rollout_graph_id="graph",
        source_provenance=SourceProvenance(recipe_id="rl.fixture", stage_id="5.1", problem_type="fixture"),
        terminal_status=TerminalStatus.SUCCESS,
        phases=(
            PhaseExecutionRecord(
                id="attempt",
                kind=PhaseKind.POLICY_CALL,
                policy="solver",
                status=PhaseStatus.COMPLETED,
                input_refs=("source.problem",),
                output_refs=("attempt.completion_text",),
                token_span=span,
                next_phase="done",
            ),
        ),
        credit_events=(
            CreditEvent(
                route="answer_credit",
                value=reward,
                policy="solver",
                phase="attempt",
                mask=CreditMask.PHASE_TOKENS,
                token_span=span,
            ),
        ),
        exported_artifacts=(),
        hidden_artifact_count=1,
    )
    return record, {(rollout_id, "attempt"): prompt_tokens}, {(rollout_id, "attempt"): completion_tokens}


def _record_with_phase_tokens(
    rollout_id: str,
    reward: float,
    *,
    prompt_tokens: tuple[int, ...],
    completion_tokens: tuple[int, int],
) -> RolloutRecord:
    record, _prompt_map, _completion_map = _record(
        rollout_id,
        reward,
        prompt_tokens=prompt_tokens,
        completion_tokens=completion_tokens,
    )
    phase = record.phases[0]
    return replace(
        record,
        phases=(
            replace(
                phase,
                prompt_token_ids=prompt_tokens,
                completion_token_ids=completion_tokens,
            ),
        ),
    )


def _record_with_train_trace(
    rollout_id: str,
    reward: float,
    *,
    prompt_tokens: tuple[int, ...],
    completion_tokens: tuple[int, int],
    completion_logprobs: tuple[float, float],
) -> RolloutRecord:
    record = _record_with_phase_tokens(
        rollout_id,
        reward,
        prompt_tokens=prompt_tokens,
        completion_tokens=completion_tokens,
    )
    phase = record.phases[0]
    return replace(
        record,
        phases=(
            replace(
                phase,
                train_trace=TokenLogprobTrace(
                    policy_id="solver",
                    phase_id="attempt",
                    prompt_token_ids=prompt_tokens,
                    completion_token_ids=completion_tokens,
                    completion_logprobs=completion_logprobs,
                    model_fingerprint="tiny-policy-before",
                    tokenizer_fingerprint="tiny-tokenizer",
                    generation_config_hash="generation-hash",
                ),
            ),
        ),
    )


def test_compute_selected_token_logprobs_gathers_actual_model_logits():
    record, prompt_map, completion_map = _record("r1", 1.0, prompt_tokens=(1, 2), completion_tokens=(4, 5))
    r2, r2_prompt, r2_completion = _record("r2", 3.0, prompt_tokens=(3,), completion_tokens=(6, 7))
    model = TinyPolicy()
    batch = build_grpo_rollout_batch([record, r2], min_group_size=2)
    prompt_map.update(r2_prompt)
    completion_map.update(r2_completion)

    logprobs = compute_selected_token_logprobs(
        model,
        TinyTokenizer(),
        [record, r2],
        batch,
        prompt_token_ids_by_phase=prompt_map,
        completion_token_ids_by_phase=completion_map,
    )

    manual_first = torch.log_softmax(model.transition_logits.weight[2], dim=-1)[4]
    manual_second = torch.log_softmax(model.transition_logits.weight[4], dim=-1)[5]
    assert torch.allclose(logprobs[0, :2], torch.stack([manual_first, manual_second]))


def test_old_logprobs_from_records_builds_batch_tensor_without_external_maps():
    r1 = _record_with_train_trace(
        "r1",
        1.0,
        prompt_tokens=(1, 2),
        completion_tokens=(4, 5),
        completion_logprobs=(-0.7, -0.6),
    )
    r2 = _record_with_train_trace(
        "r2",
        3.0,
        prompt_tokens=(3,),
        completion_tokens=(6, 7),
        completion_logprobs=(-0.5, -0.4),
    )
    batch = build_grpo_rollout_batch([r1, r2], min_group_size=2)

    old = old_logprobs_from_records([r1, r2], batch)

    assert old.shape == batch.token_mask.shape
    assert torch.allclose(old[0, :2], torch.tensor([-0.7, -0.6]))
    assert torch.allclose(old[1, :2], torch.tensor([-0.5, -0.4]))


def test_old_logprobs_from_records_rejects_stale_policy_fingerprint():
    r1 = _record_with_train_trace(
        "r1",
        1.0,
        prompt_tokens=(1, 2),
        completion_tokens=(4, 5),
        completion_logprobs=(-0.7, -0.6),
    )
    r2 = _record_with_train_trace(
        "r2",
        3.0,
        prompt_tokens=(3,),
        completion_tokens=(6, 7),
        completion_logprobs=(-0.5, -0.4),
    )
    batch = build_grpo_rollout_batch([r1, r2], min_group_size=2)

    with pytest.raises(ValueError, match="old_policy fingerprint mismatch"):
        old_logprobs_from_records(
            [r1, r2],
            batch,
            expected_policy_fingerprint="different-policy-snapshot",
        )


def test_run_rl_optimizer_step_prefers_record_old_logprobs_for_replay():
    records = [
        _record_with_train_trace(
            "r1",
            1.0,
            prompt_tokens=(1, 2),
            completion_tokens=(4, 5),
            completion_logprobs=(-4.0, -4.0),
        ),
        _record_with_train_trace(
            "r2",
            3.0,
            prompt_tokens=(3,),
            completion_tokens=(6, 7),
            completion_logprobs=(-0.1, -0.1),
        ),
    ]
    model = TinyPolicy()
    optimizer = torch.optim.SGD(model.parameters(), lr=0.2)
    before = model.transition_logits.weight.detach().clone()

    result = run_rl_optimizer_step(
        model,
        optimizer,
        records,
        tokenizer=TinyTokenizer(),
        config=RLTrainingConfig(clip_epsilon=0.2),
    )

    after = model.transition_logits.weight.detach()
    assert result.reference_logprob_kind == "old_policy"
    assert result.grad_norm > 0.0
    assert not torch.allclose(after, before)


def test_run_rl_optimizer_step_requires_old_logprobs_or_reference_model():
    r1 = _record_with_phase_tokens("r1", 1.0, prompt_tokens=(1, 2), completion_tokens=(4, 5))
    r2 = _record_with_phase_tokens("r2", 3.0, prompt_tokens=(3,), completion_tokens=(6, 7))
    model = TinyPolicy()

    with pytest.raises(ValueError, match="old logprobs are missing"):
        run_rl_optimizer_step(
            model,
            torch.optim.SGD(model.parameters(), lr=0.1),
            [r1, r2],
            tokenizer=TinyTokenizer(),
        )


def test_old_logprobs_from_records_rejects_trace_length_mismatch():
    bad = _record_with_train_trace(
        "r1",
        1.0,
        prompt_tokens=(1, 2),
        completion_tokens=(4, 5),
        completion_logprobs=(-0.7, -0.6),
    )
    phase = bad.phases[0]
    trace = phase.train_trace
    assert trace is not None
    bad = replace(
        bad,
        phases=(
            replace(
                phase,
                train_trace=replace(trace, completion_logprobs=(-0.7,)),
            ),
        ),
    )
    good = _record_with_train_trace(
        "r2",
        3.0,
        prompt_tokens=(3,),
        completion_tokens=(6, 7),
        completion_logprobs=(-0.5, -0.4),
    )
    batch = build_grpo_rollout_batch([bad, good], min_group_size=2)

    with pytest.raises(ValueError, match="old logprob count"):
        old_logprobs_from_records([bad, good], batch)


def test_compute_selected_token_logprobs_uses_phase_record_token_ids_without_maps():
    r1 = _record_with_phase_tokens("r1", 1.0, prompt_tokens=(1, 2), completion_tokens=(4, 5))
    r2 = _record_with_phase_tokens("r2", 3.0, prompt_tokens=(3,), completion_tokens=(6, 7))
    model = TinyPolicy()
    batch = build_grpo_rollout_batch([r1, r2], min_group_size=2)

    logprobs = compute_selected_token_logprobs(model, TinyTokenizer(), [r1, r2], batch)

    assert logprobs.shape == batch.token_mask.shape
    assert torch.isfinite(logprobs).all()


def test_run_rl_optimizer_step_updates_parameters_when_loss_is_nonzero():
    r1, prompt1, completion1 = _record("r1", 1.0, prompt_tokens=(1, 2), completion_tokens=(4, 5))
    r2, prompt2, completion2 = _record("r2", 3.0, prompt_tokens=(3,), completion_tokens=(6, 7))
    prompt_map = {**prompt1, **prompt2}
    completion_map = {**completion1, **completion2}
    records = [r1, r2]
    model = TinyPolicy()
    optimizer = torch.optim.SGD(model.parameters(), lr=0.2)
    old_logprobs = torch.zeros((2, 2), dtype=torch.float32)
    before = model.transition_logits.weight.detach().clone()

    result = run_rl_optimizer_step(
        model,
        optimizer,
        records,
        tokenizer=TinyTokenizer(),
        old_logprobs=old_logprobs,
        prompt_token_ids_by_phase=prompt_map,
        completion_token_ids_by_phase=completion_map,
        config=RLTrainingConfig(clip_epsilon=0.2),
    )

    after = model.transition_logits.weight.detach()
    assert result.loss != pytest.approx(0.0)
    assert result.grad_norm > 0.0
    assert result.num_examples == 2
    assert result.num_credited_tokens == 4
    assert not torch.allclose(after, before)
    assert all(param.grad is None for param in model.parameters())


def test_build_rl_trainer_runs_real_step_from_rollout_bundle_records():
    class Runtime:
        def __init__(self, model):
            self.model = model
            self.tokenizer = TinyTokenizer()

    class Sample:
        def __init__(self, records):
            self.records = records

    class Bundle:
        def __init__(self, records):
            self.sample = Sample(records)

    records = [
        _record_with_train_trace(
            "r1",
            1.0,
            prompt_tokens=(1, 2),
            completion_tokens=(4, 5),
            completion_logprobs=(-4.0, -4.0),
        ),
        _record_with_train_trace(
            "r2",
            3.0,
            prompt_tokens=(3,),
            completion_tokens=(6, 7),
            completion_logprobs=(-0.1, -0.1),
        ),
    ]
    model = TinyPolicy()
    before = model.transition_logits.weight.detach().clone()
    trainer = build_rl_trainer(
        config={
            "optimizer": {"name": "sgd", "lr": 0.2},
            "loss": {"clip_epsilon": 0.2, "min_group_size": 2},
        },
        policy_runtime=Runtime(model),
    )

    metrics = trainer.train_step(rollout_result=Bundle(records), step=5)

    after = model.transition_logits.weight.detach()
    assert metrics["step"] == 5
    assert metrics["num_examples"] == 2
    assert metrics["num_credited_tokens"] == 4
    assert metrics["grad_norm"] > 0.0
    assert not torch.allclose(after, before)


def test_run_rl_optimizer_step_rejects_missing_token_ids_and_reference_shape_mismatch():
    r1, prompt1, completion1 = _record("r1", 1.0, prompt_tokens=(1, 2), completion_tokens=(4, 5))
    r2, prompt2, completion2 = _record("r2", 3.0, prompt_tokens=(3,), completion_tokens=(6, 7))
    prompt_map = {**prompt1, **prompt2}
    model = TinyPolicy()
    optimizer = torch.optim.SGD(model.parameters(), lr=0.1)

    with pytest.raises(ValueError, match="missing completion token ids"):
        run_rl_optimizer_step(
            model,
            optimizer,
            [r1, r2],
            tokenizer=TinyTokenizer(),
            old_logprobs=torch.zeros((2, 2)),
            prompt_token_ids_by_phase=prompt_map,
            completion_token_ids_by_phase=completion1,
        )

    with pytest.raises(ValueError, match="reference logprobs shape"):
        run_rl_optimizer_step(
            model,
            optimizer,
            [r1, r2],
            tokenizer=TinyTokenizer(),
            old_logprobs=torch.zeros((2, 1)),
            prompt_token_ids_by_phase=prompt_map,
            completion_token_ids_by_phase={**completion1, **completion2},
        )


def test_run_rl_optimizer_step_rejects_credit_events_without_token_spans():
    r1, prompt1, completion1 = _record("r1", 1.0, prompt_tokens=(1, 2), completion_tokens=(4, 5))
    r2, prompt2, completion2 = _record("r2", 3.0, prompt_tokens=(3,), completion_tokens=(6, 7))
    bad = replace(
        r1,
        credit_events=(
            CreditEvent(
                route="answer_credit",
                value=1.0,
                policy="solver",
                phase="attempt",
                mask=CreditMask.PHASE_TOKENS,
                token_span=None,
            ),
        ),
    )

    model = TinyPolicy()
    with pytest.raises(ValueError, match="has no token span"):
        run_rl_optimizer_step(
            model,
            torch.optim.SGD(model.parameters(), lr=0.1),
            [bad, r2],
            tokenizer=TinyTokenizer(),
            old_logprobs=torch.zeros((2, 2)),
            prompt_token_ids_by_phase={**prompt1, **prompt2},
            completion_token_ids_by_phase={**completion1, **completion2},
        )
