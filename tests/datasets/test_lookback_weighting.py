import torch
import pytest

from olympiad_data.datasets.curriculum_sampler import CurriculumSampler, SamplerConfig


class TinyShardManager:
    pad_token_id = 0

    def __init__(self, ready_stages=None):
        self.ready_stages = set(str(stage) for stage in (ready_stages or ()))
        self.warmup_calls = []

    def has_ready_stage(self, stage):
        return str(stage) in self.ready_stages

    def ensure_stages(self, stages, difficulty):
        return None

    def warmup(self, stages, difficulty, priority_stages=None):
        self.warmup_calls.append((list(stages), difficulty, list(priority_stages or [])))

    def get_batch(self, stage, count):
        ids = torch.ones(count, 4, dtype=torch.long)
        return {
            "input_ids": ids,
            "attention_mask": torch.ones_like(ids),
            "labels": ids.clone(),
            "problem_types": ["fixture"] * count,
        }

    def get_summary(self):
        return {}


def test_lookback_weighting_default_is_uniform_even_with_bad_stage_accuracy():
    sampler = CurriculumSampler(
        TinyShardManager(),
        current_stage=3,
        config=SamplerConfig(lookback_weight_enabled=False),
        seed=123,
    )
    sampler._accuracy_window["weak"] = [0.0] * 20
    sampler._accuracy_window["strong"] = [1.0] * 20

    assert sampler._review_stage_weights(["weak", "strong"]) == [1.0, 1.0]


def test_lookback_weighting_enabled_boosts_weak_stage_with_hard_cap():
    sampler = CurriculumSampler(
        TinyShardManager(),
        current_stage=3,
        config=SamplerConfig(
            lookback_weight_enabled=True,
            lookback_weight_target_accuracy=0.95,
            lookback_weight_min_observations=6,
            lookback_weight_gain=2.0,
            lookback_weight_max_multiplier=2.0,
        ),
        seed=123,
    )
    sampler._accuracy_window["weak"] = [0.0] * 20
    sampler._accuracy_window["mid"] = [0.75] * 20
    sampler._accuracy_window["strong"] = [1.0] * 20

    assert sampler._review_stage_weights(["weak", "mid", "strong"]) == pytest.approx([2.0, 1.4, 1.0])


def test_lookback_weighting_requires_minimum_observations():
    sampler = CurriculumSampler(
        TinyShardManager(),
        current_stage=3,
        config=SamplerConfig(
            lookback_weight_enabled=True,
            lookback_weight_min_observations=6,
        ),
        seed=123,
    )
    sampler._accuracy_window["too_few"] = [0.0] * 5

    assert sampler._review_stage_weights(["too_few"]) == [1.0]


def test_eval_stage_accuracy_updates_lookback_weights_without_changing_bucket_mix():
    sampler = CurriculumSampler(
        TinyShardManager(),
        current_stage=3,
        config=SamplerConfig(
            current_weight=0.70,
            review_weight=0.30,
            preview_weight=0.0,
            adaptive_weights=False,
            lookback_weight_enabled=True,
            lookback_weight_min_observations=2,
        ),
        seed=123,
    )
    before = sampler._effective_weights

    sampler.record_stage_accuracies(
        ["weak", "weak", "strong", "strong"],
        [0.0, 0.0, 1.0, 1.0],
        update_effective_weights=False,
    )

    assert sampler._effective_weights == before
    assert sampler._review_stage_weights(["weak", "strong"]) == pytest.approx([2.0, 1.0])


def test_review_sampling_falls_back_to_current_until_lookback_shards_are_ready():
    sampler = CurriculumSampler(
        TinyShardManager(ready_stages={"6.19.1"}),
        current_stage="6.19.1",
        config=SamplerConfig(
            current_weight=0.0,
            review_weight=1.0,
            preview_weight=0.0,
            adaptive_weights=False,
        ),
        seed=123,
    )

    assert sampler._select_stage("review") == "6.19.1"


def test_review_sampling_uses_ready_lookback_shards_when_available():
    sampler = CurriculumSampler(
        TinyShardManager(ready_stages={"6.19.1", "6.18.1"}),
        current_stage="6.19.1",
        config=SamplerConfig(
            current_weight=0.0,
            review_weight=1.0,
            preview_weight=0.0,
            adaptive_weights=False,
        ),
        seed=123,
    )

    assert sampler._select_stage("review") == "6.18.1"


def test_warmup_bounds_background_review_shards_to_recent_window():
    manager = TinyShardManager()
    sampler = CurriculumSampler(
        manager,
        current_stage="6.19.1",
        config=SamplerConfig(
            adaptive_weights=False,
            background_warmup_review_limit=2,
        ),
        seed=123,
    )

    sampler.warmup()

    stages, _difficulty, priority = manager.warmup_calls[0]
    assert priority == ["6.19.1"]
    assert stages == ["6.19.1", "6.18.2", "6.18.1"]


def test_warmup_limit_zero_queues_current_stage_only():
    manager = TinyShardManager()
    sampler = CurriculumSampler(
        manager,
        current_stage="6.19.1",
        config=SamplerConfig(
            adaptive_weights=False,
            background_warmup_review_limit=0,
        ),
        seed=123,
    )

    sampler.warmup()

    stages, _difficulty, priority = manager.warmup_calls[0]
    assert priority == ["6.19.1"]
    assert stages == ["6.19.1"]
