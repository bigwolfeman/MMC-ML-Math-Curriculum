import torch

from olympiad_data.datasets.curriculum_sampler import (
    CurriculumSampler,
    SamplerBatch,
    SamplerConfig,
)


def test_sampler_batch_tensor_transforms_preserve_source_accounting_metadata():
    batch = SamplerBatch(
        input_ids=torch.tensor([[1, 2]]),
        attention_mask=torch.tensor([[1, 1]]),
        labels=torch.tensor([[-100, 2]]),
        stages=["bundle.stage1"],
        problem_types=["alignment"],
        current_count=0,
        review_count=0,
        preview_count=0,
        auxiliary_count=1,
        source_names=["semantic_compiler"],
        source_roles=["alignment"],
    )

    moved = batch.to(torch.device("cpu"))

    assert moved.auxiliary_count == 1
    assert moved.source_names == ["semantic_compiler"]
    assert moved.source_roles == ["alignment"]


class RecordingShardManager:
    pad_token_id = 0

    def __init__(self):
        self.ensure_calls = []
        self.batch_calls = []
        self.warmup_calls = []

    def _assert_real_stage(self, stage):
        assert not str(stage).startswith("bundle."), f"requested bundle shard: {stage}"

    def ensure_stages(self, stages, difficulty):
        for stage in stages:
            self._assert_real_stage(stage)
        self.ensure_calls.append((list(stages), difficulty))

    def warmup(self, stages, difficulty, priority_stages=None):
        for stage in stages:
            self._assert_real_stage(stage)
        for stage in priority_stages or []:
            self._assert_real_stage(stage)
        self.warmup_calls.append((list(stages), difficulty, list(priority_stages or [])))

    def get_batch(self, stage, count):
        self._assert_real_stage(stage)
        self.batch_calls.append((stage, count))
        ids = torch.full((count, 4), int(str(stage).split(".")[1]), dtype=torch.long)
        mask = torch.ones(count, 4, dtype=torch.long)
        labels = ids.clone()
        labels[:, 0] = -100
        return {
            "input_ids": ids,
            "attention_mask": mask,
            "labels": labels,
            "problem_types": ["math"] * count,
        }

    def get_sample(self, stage):
        batch = self.get_batch(stage, 1)
        return {
            key: value[0] if isinstance(value, torch.Tensor) else value[0]
            for key, value in batch.items()
        }

    def generate_evaluation_batch(self, stage, count, *, eval_seed, difficulty):
        self._assert_real_stage(stage)
        ids = torch.full((count, 3), int(str(stage).split(".")[1]), dtype=torch.long)
        return {
            "input_ids": ids,
            "attention_mask": torch.ones_like(ids),
            "labels": ids.clone(),
            "stages": [stage] * count,
            "problem_types": [f"holdout-{eval_seed}"] * count,
        }


def test_current_bundle_samples_member_stages_only():
    manager = RecordingShardManager()
    sampler = CurriculumSampler(
        manager,
        current_stage="bundle.20.core",
        config=SamplerConfig(
            current_weight=1.0,
            review_weight=0.0,
            preview_weight=0.0,
            adaptive_weights=False,
        ),
        bundle_stage_map={"bundle.20.core": ["20.1", "20.2", "20.3"]},
        seed=123,
    )

    batch = sampler.get_batch(48)

    assert set(batch.stages) <= {"20.1", "20.2", "20.3"}
    assert set(batch.stages) == {"20.1", "20.2", "20.3"}
    assert batch.current_count == 48
    assert all(not str(stage).startswith("bundle.") for stage, _ in manager.batch_calls)
    assert all(
        not str(stage).startswith("bundle.")
        for stages, _difficulty in manager.ensure_calls
        for stage in stages
    )


def test_bundle_warmup_expands_priority_and_required_stages():
    manager = RecordingShardManager()
    sampler = CurriculumSampler(
        manager,
        current_stage="bundle.20.core",
        config=SamplerConfig(adaptive_weights=False),
        bundle_stage_map={"bundle.20.core": ["20.1", "20.2"]},
        seed=123,
    )

    sampler.warmup(extra_stages=["bundle.20.core"])

    assert manager.warmup_calls == [
        (["20.1", "20.2"], sampler.config.difficulty, ["20.1", "20.2"])
    ]


def test_set_stage_uses_bounded_warmup_instead_of_full_history_ensure():
    manager = RecordingShardManager()
    sampler = CurriculumSampler(
        manager,
        current_stage="2.15",
        config=SamplerConfig(
            adaptive_weights=False,
            disable_preview=True,
            background_warmup_review_limit=4,
        ),
        seed=123,
    )

    sampler.set_stage("2.16.2")

    assert manager.ensure_calls == []
    assert len(manager.warmup_calls) == 1
    stages, difficulty, priority = manager.warmup_calls[0]
    assert priority == ["2.16.2"]
    assert stages[0] == "2.16.2"
    assert len(stages) == 5
    assert difficulty == sampler.config.difficulty


def test_fully_precomputed_stage1_skips_bundle_shard_warmup():
    manager = RecordingShardManager()
    sampler = CurriculumSampler(
        manager,
        current_stage="bundle.stage1",
        config=SamplerConfig(
            auxiliary_source=object(),
            auxiliary_weight=1.0,
            adaptive_weights=False,
        ),
        bundle_stage_map={"bundle.stage1": [f"2.{index}" for index in range(1, 886)]},
        seed=123,
    )

    sampler.warmup()

    assert manager.warmup_calls == []


def test_explicit_stage_pool_batch_uses_eval_members_only():
    manager = RecordingShardManager()
    sampler = CurriculumSampler(
        manager,
        current_stage="bundle.20.core",
        config=SamplerConfig(adaptive_weights=False),
        bundle_stage_map={
            "bundle.20.core": ["20.1", "20.2"],
            "bundle.20.eval": ["20.13", "20.14"],
        },
        seed=7,
    )

    batch = sampler.get_batch_for_stages(["bundle.20.eval"], 32)

    assert set(batch.stages) == {"20.13", "20.14"}
    assert all(not str(stage).startswith("bundle.") for stage, _ in manager.batch_calls)


def test_holdout_batch_is_balanced_and_does_not_mutate_sampler_state():
    manager = RecordingShardManager()
    sampler = CurriculumSampler(
        manager,
        current_stage="bundle.20.core",
        config=SamplerConfig(adaptive_weights=False),
        bundle_stage_map={"bundle.20.core": ["20.1", "20.2", "20.3"]},
        seed=7,
    )
    before = sampler.state_dict()

    batch = sampler.get_evaluation_batch_for_stages(
        ["bundle.20.core"], 8, eval_seed=991
    )

    after = sampler.state_dict()
    assert batch.stages == [
        "20.1", "20.2", "20.3", "20.1", "20.2", "20.3", "20.1", "20.2"
    ]
    assert batch.current_count == 8
    assert batch.review_count == batch.preview_count == batch.auxiliary_count == 0
    assert batch.source_names == ["certified_holdout"] * 8
    assert before == after


def test_bundle_preview_and_review_never_request_bundle_or_legacy_next_stage():
    manager = RecordingShardManager()
    sampler = CurriculumSampler(
        manager,
        current_stage="bundle.20.core",
        config=SamplerConfig(
            current_weight=0.0,
            review_weight=0.5,
            preview_weight=0.5,
            disable_preview=False,
            adaptive_weights=False,
        ),
        bundle_stage_map={"bundle.20.core": ["20.1", "20.2"]},
        seed=11,
    )

    batch = sampler.get_batch(64)

    assert set(batch.stages) == {"20.1", "20.2"}
    assert all(not str(stage).startswith("bundle.") for stage, _ in manager.batch_calls)
