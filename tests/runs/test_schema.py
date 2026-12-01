"""
Tests for olympiad_data.runs.schema

Test coverage:
- Stage ID validation (decimal, integer, legacy letter formats)
- CompletionCriteria validation (mode-specific required fields)
- CheckpointStrategy validation
- StageSpec validation
- RunConfig validation and cross-field checks
- Serialization roundtrips (to_dict/from_dict, to_yaml/from_yaml)
- slice_stages() method
- get_stage(), get_stage_completion(), get_stage_checkpoint() methods
- Lookback exclusion methods
"""

import tempfile
from pathlib import Path

import pytest
import yaml

from olympiad_data.runs.schema import (
    validate_stage_id,
    CompletionCriteria,
    CheckpointStrategy,
    StageSpec,
    RunConfig,
)
from olympiad_data.curriculum.stages import SUBSTAGE_CONFIGS


# =============================================================================
# Test Stage ID Validation
# =============================================================================

class TestStageIdValidation:
    """Test stage ID format validation."""

    def test_valid_integer_stages(self):
        """Should accept integer stage IDs."""
        valid_ids = ["0", "1", "2", "10", "12"]
        for stage_id in valid_ids:
            validate_stage_id(stage_id)  # Should not raise

    def test_valid_decimal_substages(self):
        """Should accept decimal substage IDs."""
        valid_ids = ["2.1", "2.2", "2.10", "3.1", "10.99"]
        for stage_id in valid_ids:
            validate_stage_id(stage_id)  # Should not raise

    def test_valid_legacy_letter_substages(self):
        """Should accept legacy letter substage IDs."""
        valid_ids = ["2a", "2b", "3aa", "10z"]
        for stage_id in valid_ids:
            validate_stage_id(stage_id)  # Should not raise

    def test_valid_sub_substages(self):
        """Should accept valid nested decimal substage formats."""
        valid_sub_substages = [
            "2.10.1",
            "2.10.2",
            "2.10.3",
            "2.1.1",
            "2.1.1.1",
            "3.5.2",
            "3.15.3.1",
        ]
        for stage_id in valid_sub_substages:
            validate_stage_id(stage_id)  # Should not raise

    def test_invalid_stage_ids(self):
        """Should reject invalid stage ID formats."""
        invalid_ids = [
            "foo",           # Not a stage ID
            "2-1",           # Wrong separator
            "stage2",        # Text prefix
            "",              # Empty
            "2.",            # Trailing decimal
            ".1",            # Leading decimal
        ]
        for stage_id in invalid_ids:
            with pytest.raises(ValueError, match="Invalid stage_id format"):
                validate_stage_id(stage_id)


# =============================================================================
# Test CompletionCriteria
# =============================================================================

class TestCompletionCriteria:
    """Test CompletionCriteria validation and serialization."""

    def test_aime_accuracy_mode_valid(self):
        """Should create valid aime_accuracy completion criteria."""
        criteria = CompletionCriteria(
            mode="aime_accuracy",
            consecutive_perfect_evals=3,
            timeout_steps=50000,
        )
        assert criteria.mode == "aime_accuracy"
        assert criteria.consecutive_perfect_evals == 3
        assert criteria.timeout_steps == 50000

    def test_aime_accuracy_missing_required_field(self):
        """Should require consecutive_perfect_evals for aime_accuracy mode."""
        with pytest.raises(ValueError, match="consecutive_perfect_evals required"):
            CompletionCriteria(mode="aime_accuracy")

    def test_aime_accuracy_invalid_evals(self):
        """Should validate consecutive_perfect_evals >= 1."""
        with pytest.raises(ValueError, match="must be >= 1"):
            CompletionCriteria(
                mode="aime_accuracy",
                consecutive_perfect_evals=0,
            )

    def test_steps_mode_valid(self):
        """Should create valid steps completion criteria."""
        criteria = CompletionCriteria(
            mode="steps",
            max_steps=10000,
        )
        assert criteria.mode == "steps"
        assert criteria.max_steps == 10000

    def test_steps_missing_required_field(self):
        """Should require max_steps for steps mode."""
        with pytest.raises(ValueError, match="max_steps required"):
            CompletionCriteria(mode="steps")

    def test_steps_invalid_value(self):
        """Should validate max_steps >= 1."""
        with pytest.raises(ValueError, match="must be >= 1"):
            CompletionCriteria(mode="steps", max_steps=0)

    def test_loss_mode_valid(self):
        """Should create valid loss completion criteria."""
        criteria = CompletionCriteria(
            mode="loss",
            loss_threshold=0.01,
            timeout_steps=100000,
        )
        assert criteria.mode == "loss"
        assert criteria.loss_threshold == 0.01

    def test_loss_missing_required_field(self):
        """Should require loss_threshold for loss mode."""
        with pytest.raises(ValueError, match="loss_threshold required"):
            CompletionCriteria(mode="loss")

    def test_loss_invalid_value(self):
        """Should validate loss_threshold > 0."""
        with pytest.raises(ValueError, match="must be > 0"):
            CompletionCriteria(mode="loss", loss_threshold=0)

        with pytest.raises(ValueError, match="must be > 0"):
            CompletionCriteria(mode="loss", loss_threshold=-0.5)

    def test_invalid_mode(self):
        """Should reject invalid completion mode."""
        with pytest.raises(ValueError, match="mode must be one of"):
            CompletionCriteria(mode="invalid_mode")

    def test_invalid_timeout_steps(self):
        """Should validate timeout_steps >= 1."""
        with pytest.raises(ValueError, match="timeout_steps must be >= 1"):
            CompletionCriteria(
                mode="steps",
                max_steps=1000,
                timeout_steps=0,
            )

    def test_to_dict_aime_accuracy(self):
        """Should serialize aime_accuracy criteria to dict."""
        criteria = CompletionCriteria(
            mode="aime_accuracy",
            consecutive_perfect_evals=3,
            timeout_steps=50000,
        )
        data = criteria.to_dict()

        assert data["mode"] == "aime_accuracy"
        assert data["consecutive_perfect_evals"] == 3
        # Non-default timeout should be included
        assert data["timeout_steps"] == 50000

    def test_to_dict_steps(self):
        """Should serialize steps criteria to dict."""
        criteria = CompletionCriteria(
            mode="steps",
            max_steps=10000,
        )
        data = criteria.to_dict()

        assert data["mode"] == "steps"
        assert data["max_steps"] == 10000
        # Default timeout should not be included
        assert "timeout_steps" not in data

    def test_to_dict_loss(self):
        """Should serialize loss criteria to dict."""
        criteria = CompletionCriteria(
            mode="loss",
            loss_threshold=0.01,
        )
        data = criteria.to_dict()

        assert data["mode"] == "loss"
        assert data["loss_threshold"] == 0.01

    def test_from_dict_roundtrip(self):
        """Should roundtrip through to_dict/from_dict."""
        original = CompletionCriteria(
            mode="aime_accuracy",
            consecutive_perfect_evals=5,
            timeout_steps=75000,
        )

        data = original.to_dict()
        restored = CompletionCriteria.from_dict(data)

        assert restored.mode == original.mode
        assert restored.consecutive_perfect_evals == original.consecutive_perfect_evals
        assert restored.timeout_steps == original.timeout_steps

    def test_none_timeout_disables_safety_limit_and_roundtrips(self):
        original = CompletionCriteria(
            mode="aime_accuracy",
            consecutive_perfect_evals=3,
            timeout_steps=None,
        )

        data = original.to_dict()
        restored = CompletionCriteria.from_dict(data)

        assert data["timeout_steps"] is None
        assert restored.timeout_steps is None


# =============================================================================
# Test CheckpointStrategy
# =============================================================================

class TestCheckpointStrategy:
    """Test CheckpointStrategy validation and serialization."""

    def test_interval_mode_valid(self):
        """Should create valid interval checkpoint strategy."""
        strategy = CheckpointStrategy(
            mode="interval",
            interval_steps=1000,
            save_optimizer=True,
            save_curriculum=True,
        )
        assert strategy.mode == "interval"
        assert strategy.interval_steps == 1000

    def test_interval_missing_required_field(self):
        """Should require interval_steps for interval mode."""
        with pytest.raises(ValueError, match="interval_steps required"):
            CheckpointStrategy(mode="interval")

    def test_interval_invalid_steps(self):
        """Should validate interval_steps >= 1."""
        with pytest.raises(ValueError, match="must be >= 1"):
            CheckpointStrategy(mode="interval", interval_steps=0)

    def test_on_complete_mode(self):
        """Should create on_complete checkpoint strategy."""
        strategy = CheckpointStrategy(mode="on_complete")
        assert strategy.mode == "on_complete"
        assert strategy.save_optimizer is True  # Default

    def test_on_enter_mode(self):
        """Should create on_enter checkpoint strategy."""
        strategy = CheckpointStrategy(mode="on_enter")
        assert strategy.mode == "on_enter"

    def test_never_mode(self):
        """Should create never checkpoint strategy."""
        strategy = CheckpointStrategy(mode="never")
        assert strategy.mode == "never"

    def test_invalid_mode(self):
        """Should reject invalid checkpoint mode."""
        with pytest.raises(ValueError, match="mode must be one of"):
            CheckpointStrategy(mode="invalid_mode")

    def test_invalid_save_optimizer_type(self):
        """Should validate save_optimizer is bool."""
        with pytest.raises(TypeError, match="must be bool"):
            CheckpointStrategy(mode="on_complete", save_optimizer="yes")

    def test_invalid_save_curriculum_type(self):
        """Should validate save_curriculum is bool."""
        with pytest.raises(TypeError, match="must be bool"):
            CheckpointStrategy(mode="on_complete", save_curriculum=1)

    def test_to_dict_interval(self):
        """Should serialize interval strategy to dict."""
        strategy = CheckpointStrategy(
            mode="interval",
            interval_steps=5000,
            save_optimizer=False,
        )
        data = strategy.to_dict()

        assert data["mode"] == "interval"
        assert data["interval_steps"] == 5000
        # Non-default values should be included
        assert data["save_optimizer"] is False
        # Default values should not be included
        assert "save_curriculum" not in data

    def test_to_dict_on_complete(self):
        """Should serialize on_complete strategy to dict."""
        strategy = CheckpointStrategy(mode="on_complete")
        data = strategy.to_dict()

        assert data["mode"] == "on_complete"
        # Default values should not be included
        assert "save_optimizer" not in data
        assert "save_curriculum" not in data

    def test_from_dict_roundtrip(self):
        """Should roundtrip through to_dict/from_dict."""
        original = CheckpointStrategy(
            mode="interval",
            interval_steps=2000,
            save_optimizer=False,
            save_curriculum=True,
        )

        data = original.to_dict()
        restored = CheckpointStrategy.from_dict(data)

        assert restored.mode == original.mode
        assert restored.interval_steps == original.interval_steps
        assert restored.save_optimizer == original.save_optimizer
        assert restored.save_curriculum == original.save_curriculum


# =============================================================================
# Test StageSpec
# =============================================================================

class TestStageSpec:
    """Test StageSpec validation and serialization."""

    def test_minimal_stage_spec(self):
        """Should create minimal stage spec."""
        spec = StageSpec(
            stage_id="2.1",
            description="Test stage",
        )
        assert spec.stage_id == "2.1"
        assert spec.description == "Test stage"
        assert spec.completion is None
        assert spec.checkpoint is None
        assert spec.difficulty is None

    def test_stage_spec_with_completion(self):
        """Should create stage spec with completion criteria."""
        completion = CompletionCriteria(mode="steps", max_steps=1000)
        spec = StageSpec(
            stage_id="2.1",
            description="Test stage",
            completion=completion,
        )
        assert spec.completion is completion

    def test_stage_spec_with_checkpoint(self):
        """Should create stage spec with checkpoint strategy."""
        checkpoint = CheckpointStrategy(mode="on_complete")
        spec = StageSpec(
            stage_id="2.1",
            description="Test stage",
            checkpoint=checkpoint,
        )
        assert spec.checkpoint is checkpoint

    def test_stage_spec_with_difficulty(self):
        """Should create stage spec with difficulty."""
        spec = StageSpec(
            stage_id="2.1",
            description="Test stage",
            difficulty=0.7,
        )
        assert spec.difficulty == 0.7

    def test_invalid_stage_id(self):
        """Should reject invalid stage ID."""
        with pytest.raises(ValueError, match="Invalid stage_id format"):
            StageSpec(stage_id="invalid", description="Test")

    def test_empty_stage_id(self):
        """Should reject empty stage ID."""
        with pytest.raises(ValueError, match="cannot be empty"):
            StageSpec(stage_id="", description="Test")

    def test_empty_description(self):
        """Should reject empty description."""
        with pytest.raises(ValueError, match="cannot be empty"):
            StageSpec(stage_id="2.1", description="")

    def test_invalid_difficulty_range(self):
        """Should validate difficulty in [0.0, 1.0]."""
        with pytest.raises(ValueError, match="must be in"):
            StageSpec(stage_id="2.1", description="Test", difficulty=1.5)

        with pytest.raises(ValueError, match="must be in"):
            StageSpec(stage_id="2.1", description="Test", difficulty=-0.1)

    def test_invalid_difficulty_schedule(self):
        """Should validate difficulty_schedule values."""
        with pytest.raises(ValueError, match="difficulty_schedule must be one of"):
            StageSpec(
                stage_id="2.1",
                description="Test",
                difficulty_schedule="invalid",
            )

    def test_invalid_current_focus_pct(self):
        """Should validate current_focus_pct in [0.0, 1.0]."""
        with pytest.raises(ValueError, match="must be in"):
            StageSpec(
                stage_id="2.1",
                description="Test",
                current_focus_pct=1.5,
            )

    def test_invalid_review_pct(self):
        """Should validate review_pct in [0.0, 1.0]."""
        with pytest.raises(ValueError, match="must be in"):
            StageSpec(
                stage_id="2.1",
                description="Test",
                review_pct=-0.1,
            )

    def test_exclude_from_lookback(self):
        """Should handle exclude_from_lookback flag."""
        spec = StageSpec(
            stage_id="2.1",
            description="Test",
            exclude_from_lookback=True,
        )
        assert spec.exclude_from_lookback is True

    def test_to_dict_minimal(self):
        """Should serialize minimal stage spec to dict."""
        spec = StageSpec(stage_id="2.1", description="Test stage")
        data = spec.to_dict()

        assert data["stage_id"] == "2.1"
        assert data["description"] == "Test stage"
        # Optional fields should not be included
        assert "completion" not in data
        assert "checkpoint" not in data
        assert "difficulty" not in data

    def test_to_dict_with_nested_objects(self):
        """Should serialize nested completion/checkpoint objects."""
        spec = StageSpec(
            stage_id="2.1",
            description="Test",
            completion=CompletionCriteria(mode="steps", max_steps=1000),
            checkpoint=CheckpointStrategy(mode="on_complete"),
        )
        data = spec.to_dict()

        assert "completion" in data
        assert data["completion"]["mode"] == "steps"
        assert "checkpoint" in data
        assert data["checkpoint"]["mode"] == "on_complete"

    def test_from_dict_roundtrip(self):
        """Should roundtrip through to_dict/from_dict."""
        original = StageSpec(
            stage_id="2.5",
            description="Test stage",
            completion=CompletionCriteria(mode="steps", max_steps=5000),
            checkpoint=CheckpointStrategy(mode="interval", interval_steps=1000),
            difficulty=0.6,
            exclude_from_lookback=True,
        )

        data = original.to_dict()
        restored = StageSpec.from_dict(data)

        assert restored.stage_id == original.stage_id
        assert restored.description == original.description
        assert restored.difficulty == original.difficulty
        assert restored.exclude_from_lookback == original.exclude_from_lookback
        assert restored.completion.mode == original.completion.mode
        assert restored.checkpoint.mode == original.checkpoint.mode

    def test_bundle_stage_spec_roundtrip(self):
        """Bundle specs should preserve sample/eval member substages."""
        original = StageSpec(
            stage_id="bundle.20.core",
            description="Stage 20 core bundle",
            sample_stages=["20.1", "20.2", "20.3"],
            eval_stages=["20.1", "20.3"],
            completion=CompletionCriteria(mode="steps", max_steps=600),
        )

        data = original.to_dict()
        restored = StageSpec.from_dict(data)

        assert restored.is_bundle is True
        assert restored.stage_id == "bundle.20.core"
        assert restored.sample_stages == ["20.1", "20.2", "20.3"]
        assert restored.eval_stages == ["20.1", "20.3"]
        assert restored.to_dict()["sample_stages"] == ["20.1", "20.2", "20.3"]

    def test_bundle_rejects_bundle_members(self):
        """Bundle members must be real shard-backed stage IDs."""
        with pytest.raises(ValueError, match="Invalid stage_id format"):
            StageSpec(
                stage_id="bundle.20.outer",
                description="Bad nested bundle",
                sample_stages=["bundle.20.inner"],
            )


# =============================================================================
# Test RunConfig
# =============================================================================

class TestRunConfig:
    """Test RunConfig validation and serialization."""

    def create_minimal_config(self) -> RunConfig:
        """Helper to create minimal valid config."""
        return RunConfig(
            name="test_config",
            description="Test configuration",
            stages=[
                StageSpec(stage_id="2.1", description="Stage 1"),
                StageSpec(stage_id="2.2", description="Stage 2"),
            ],
            default_completion=CompletionCriteria(mode="steps", max_steps=1000),
            default_checkpoint=CheckpointStrategy(mode="on_complete"),
        )

    def test_minimal_config(self):
        """Should create minimal valid config."""
        config = self.create_minimal_config()
        assert config.name == "test_config"
        assert len(config.stages) == 2
        assert config.mode == "mixed"  # Default

    def test_empty_name(self):
        """Should reject empty name."""
        with pytest.raises(ValueError, match="name cannot be empty"):
            RunConfig(
                name="",
                description="Test",
                stages=[StageSpec("2.1", "Test")],
                default_completion=CompletionCriteria(mode="steps", max_steps=1000),
                default_checkpoint=CheckpointStrategy(mode="on_complete"),
            )

    def test_empty_description(self):
        """Should reject empty description."""
        with pytest.raises(ValueError, match="description cannot be empty"):
            RunConfig(
                name="test",
                description="",
                stages=[StageSpec("2.1", "Test")],
                default_completion=CompletionCriteria(mode="steps", max_steps=1000),
                default_checkpoint=CheckpointStrategy(mode="on_complete"),
            )

    def test_empty_stages_list(self):
        """Should reject empty stages list."""
        with pytest.raises(ValueError, match="stages list cannot be empty"):
            RunConfig(
                name="test",
                description="Test",
                stages=[],
                default_completion=CompletionCriteria(mode="steps", max_steps=1000),
                default_checkpoint=CheckpointStrategy(mode="on_complete"),
            )

    def test_duplicate_stage_ids(self):
        """Should reject duplicate stage IDs."""
        with pytest.raises(ValueError, match="Duplicate stage IDs"):
            RunConfig(
                name="test",
                description="Test",
                stages=[
                    StageSpec("2.1", "Test 1"),
                    StageSpec("2.2", "Test 2"),
                    StageSpec("2.1", "Test 3"),  # Duplicate
                ],
                default_completion=CompletionCriteria(mode="steps", max_steps=1000),
                default_checkpoint=CheckpointStrategy(mode="on_complete"),
            )

    def test_invalid_mode(self):
        """Should reject invalid training mode."""
        with pytest.raises(ValueError, match="mode must be one of"):
            RunConfig(
                name="test",
                description="Test",
                stages=[StageSpec("2.1", "Test")],
                default_completion=CompletionCriteria(mode="steps", max_steps=1000),
                default_checkpoint=CheckpointStrategy(mode="on_complete"),
                mode="invalid",
            )

    def test_invalid_batch_size(self):
        """Should validate batch_size >= 1."""
        with pytest.raises(ValueError, match="batch_size must be >= 1"):
            RunConfig(
                name="test",
                description="Test",
                stages=[StageSpec("2.1", "Test")],
                default_completion=CompletionCriteria(mode="steps", max_steps=1000),
                default_checkpoint=CheckpointStrategy(mode="on_complete"),
                batch_size=0,
            )

    def test_invalid_learning_rate(self):
        """Should validate learning_rate > 0."""
        with pytest.raises(ValueError, match="learning_rate must be > 0"):
            RunConfig(
                name="test",
                description="Test",
                stages=[StageSpec("2.1", "Test")],
                default_completion=CompletionCriteria(mode="steps", max_steps=1000),
                default_checkpoint=CheckpointStrategy(mode="on_complete"),
                learning_rate=0,
            )

    def test_invalid_eval_every(self):
        """Should validate eval_every >= 1."""
        with pytest.raises(ValueError, match="eval_every must be >= 1"):
            RunConfig(
                name="test",
                description="Test",
                stages=[StageSpec("2.1", "Test")],
                default_completion=CompletionCriteria(mode="steps", max_steps=1000),
                default_checkpoint=CheckpointStrategy(mode="on_complete"),
                eval_every=0,
            )

    def test_invalid_resume_from_stage(self):
        """Should validate resume_from_stage is in stages list."""
        with pytest.raises(ValueError, match="not found in stages"):
            RunConfig(
                name="test",
                description="Test",
                stages=[StageSpec("2.1", "Test"), StageSpec("2.2", "Test")],
                default_completion=CompletionCriteria(mode="steps", max_steps=1000),
                default_checkpoint=CheckpointStrategy(mode="on_complete"),
                resume_from_stage="2.99",  # Not in stages
            )

    def test_get_stage(self):
        """Should get stage by ID."""
        config = self.create_minimal_config()
        stage = config.get_stage("2.1")
        assert stage.stage_id == "2.1"

    def test_get_stage_not_found(self):
        """Should raise KeyError for unknown stage."""
        config = self.create_minimal_config()
        with pytest.raises(KeyError, match="Stage not found"):
            config.get_stage("2.99")

    def test_get_stage_completion_default(self):
        """Should return default completion for stage without override."""
        config = self.create_minimal_config()
        completion = config.get_stage_completion("2.1")
        assert completion is config.default_completion

    def test_get_stage_completion_override(self):
        """Should return stage completion override."""
        stage_completion = CompletionCriteria(mode="steps", max_steps=500)
        config = RunConfig(
            name="test",
            description="Test",
            stages=[
                StageSpec("2.1", "Test", completion=stage_completion),
            ],
            default_completion=CompletionCriteria(mode="steps", max_steps=1000),
            default_checkpoint=CheckpointStrategy(mode="on_complete"),
        )
        completion = config.get_stage_completion("2.1")
        assert completion is stage_completion

    def test_get_stage_checkpoint_default(self):
        """Should return default checkpoint for stage without override."""
        config = self.create_minimal_config()
        checkpoint = config.get_stage_checkpoint("2.1")
        assert checkpoint is config.default_checkpoint

    def test_get_stage_checkpoint_override(self):
        """Should return stage checkpoint override."""
        stage_checkpoint = CheckpointStrategy(mode="interval", interval_steps=100)
        config = RunConfig(
            name="test",
            description="Test",
            stages=[
                StageSpec("2.1", "Test", checkpoint=stage_checkpoint),
            ],
            default_completion=CompletionCriteria(mode="steps", max_steps=1000),
            default_checkpoint=CheckpointStrategy(mode="on_complete"),
        )
        checkpoint = config.get_stage_checkpoint("2.1")
        assert checkpoint is stage_checkpoint

    def test_stage_ids_property(self):
        """Should return ordered list of stage IDs."""
        config = self.create_minimal_config()
        assert config.stage_ids == ["2.1", "2.2"]

    def test_bundle_helpers(self):
        """RunConfig should expose bundle member mappings."""
        config = RunConfig(
            name="test",
            description="Test",
            stages=[
                StageSpec(
                    "bundle.20.core",
                    "Stage 20 core bundle",
                    sample_stages=["20.1", "20.2"],
                    eval_stages=["20.2"],
                ),
            ],
            default_completion=CompletionCriteria(mode="steps", max_steps=1000),
            default_checkpoint=CheckpointStrategy(mode="on_complete"),
        )

        assert config.is_bundle("bundle.20.core") is True
        assert config.get_sample_stages("bundle.20.core") == ["20.1", "20.2"]
        assert config.get_eval_stages("bundle.20.core") == ["20.2"]
        assert config.get_bundle_map() == {"bundle.20.core": ["20.1", "20.2"]}

    def test_get_lookback_exclusions_global(self):
        """Should return global lookback exclusions."""
        config = RunConfig(
            name="test",
            description="Test",
            stages=[
                StageSpec("2.1", "Test"),
                StageSpec("2.2", "Test"),
            ],
            default_completion=CompletionCriteria(mode="steps", max_steps=1000),
            default_checkpoint=CheckpointStrategy(mode="on_complete"),
            exclude_from_lookback=["2.1"],
        )
        exclusions = config.get_lookback_exclusions()
        assert exclusions == {"2.1"}

    def test_get_lookback_exclusions_per_stage(self):
        """Should combine global and per-stage exclusions."""
        config = RunConfig(
            name="test",
            description="Test",
            stages=[
                StageSpec("2.1", "Test", exclude_from_lookback=True),
                StageSpec("2.2", "Test"),
                StageSpec("2.3", "Test"),
            ],
            default_completion=CompletionCriteria(mode="steps", max_steps=1000),
            default_checkpoint=CheckpointStrategy(mode="on_complete"),
            exclude_from_lookback=["2.3"],
        )
        exclusions = config.get_lookback_exclusions()
        assert exclusions == {"2.1", "2.3"}

    def test_get_lookback_stages(self):
        """Should return stages available for lookback."""
        config = RunConfig(
            name="test",
            description="Test",
            stages=[
                StageSpec("2.1", "Test"),
                StageSpec("2.2", "Test"),
                StageSpec("2.3", "Test"),
                StageSpec("2.4", "Test"),
            ],
            default_completion=CompletionCriteria(mode="steps", max_steps=1000),
            default_checkpoint=CheckpointStrategy(mode="on_complete"),
            exclude_from_lookback=["2.2"],
        )

        # From 2.4, should get 2.1 and 2.3 (excluding 2.2)
        lookback = config.get_lookback_stages("2.4")
        assert lookback == ["2.1", "2.3"]

    def test_get_lookback_stages_none_available(self):
        """Should return empty list if no stages available."""
        config = self.create_minimal_config()
        lookback = config.get_lookback_stages("2.1")  # First stage
        assert lookback == []

    def test_get_next_stage(self):
        """Should return next stage ID."""
        config = self.create_minimal_config()
        next_stage = config.get_next_stage("2.1")
        assert next_stage == "2.2"

    def test_get_next_stage_at_end(self):
        """Should return None at end of stages."""
        config = self.create_minimal_config()
        next_stage = config.get_next_stage("2.2")
        assert next_stage is None

    def test_slice_stages_start_only(self):
        """Should slice from start stage to end."""
        config = RunConfig(
            name="test",
            description="Test",
            stages=[
                StageSpec("2.1", "Test"),
                StageSpec("2.2", "Test"),
                StageSpec("2.3", "Test"),
                StageSpec("2.4", "Test"),
            ],
            default_completion=CompletionCriteria(mode="steps", max_steps=1000),
            default_checkpoint=CheckpointStrategy(mode="on_complete"),
        )

        sliced = config.slice_stages(start_stage="2.2")
        assert sliced.stage_ids == ["2.2", "2.3", "2.4"]

    def test_slice_stages_end_only(self):
        """Should slice from beginning to end stage."""
        config = RunConfig(
            name="test",
            description="Test",
            stages=[
                StageSpec("2.1", "Test"),
                StageSpec("2.2", "Test"),
                StageSpec("2.3", "Test"),
                StageSpec("2.4", "Test"),
            ],
            default_completion=CompletionCriteria(mode="steps", max_steps=1000),
            default_checkpoint=CheckpointStrategy(mode="on_complete"),
        )

        sliced = config.slice_stages(end_stage="2.3")
        assert sliced.stage_ids == ["2.1", "2.2", "2.3"]

    def test_slice_stages_start_and_end(self):
        """Should slice from start to end stage (inclusive)."""
        config = RunConfig(
            name="test",
            description="Test",
            stages=[
                StageSpec("2.1", "Test"),
                StageSpec("2.2", "Test"),
                StageSpec("2.3", "Test"),
                StageSpec("2.4", "Test"),
            ],
            default_completion=CompletionCriteria(mode="steps", max_steps=1000),
            default_checkpoint=CheckpointStrategy(mode="on_complete"),
        )

        sliced = config.slice_stages(start_stage="2.2", end_stage="2.3")
        assert sliced.stage_ids == ["2.2", "2.3"]

    def test_slice_stages_invalid_start(self):
        """Should raise ValueError for invalid start stage."""
        config = self.create_minimal_config()
        with pytest.raises(ValueError, match="not in config"):
            config.slice_stages(start_stage="2.99")

    def test_slice_stages_invalid_end(self):
        """Should raise ValueError for invalid end stage."""
        config = self.create_minimal_config()
        with pytest.raises(ValueError, match="not in config"):
            config.slice_stages(end_stage="2.99")

    def test_slice_stages_invalid_order(self):
        """Should raise ValueError if start comes after end."""
        config = RunConfig(
            name="test",
            description="Test",
            stages=[
                StageSpec("2.1", "Test"),
                StageSpec("2.2", "Test"),
                StageSpec("2.3", "Test"),
            ],
            default_completion=CompletionCriteria(mode="steps", max_steps=1000),
            default_checkpoint=CheckpointStrategy(mode="on_complete"),
        )

        with pytest.raises(ValueError, match="must come before"):
            config.slice_stages(start_stage="2.3", end_stage="2.1")

    def test_to_dict_minimal(self):
        """Should serialize minimal config to dict."""
        config = self.create_minimal_config()
        data = config.to_dict()

        assert data["name"] == "test_config"
        assert data["description"] == "Test configuration"
        assert len(data["stages"]) == 2
        assert "default_completion" in data
        assert "default_checkpoint" in data
        # Defaults should not be included
        assert "mode" not in data  # Default is "mixed"
        assert "default_difficulty" not in data  # Default is 1.0

    def test_to_dict_with_overrides(self):
        """Should include non-default values in dict."""
        config = RunConfig(
            name="test",
            description="Test",
            stages=[StageSpec("2.1", "Test")],
            default_completion=CompletionCriteria(mode="steps", max_steps=1000),
            default_checkpoint=CheckpointStrategy(mode="on_complete"),
            mode="sequential",
            batch_size=64,
            learning_rate=1e-4,
            eval_every=500,
            exclude_from_lookback=["2.1"],
        )
        data = config.to_dict()

        assert data["mode"] == "sequential"
        assert data["batch_size"] == 64
        assert data["learning_rate"] == 1e-4
        assert data["eval_every"] == 500
        assert data["exclude_from_lookback"] == ["2.1"]

    def test_from_dict_roundtrip(self):
        """Should roundtrip through to_dict/from_dict."""
        original = RunConfig(
            name="test_roundtrip",
            description="Roundtrip test",
            stages=[
                StageSpec("2.1", "Test 1"),
                StageSpec("2.2", "Test 2"),
            ],
            default_completion=CompletionCriteria(mode="steps", max_steps=5000),
            default_checkpoint=CheckpointStrategy(mode="interval", interval_steps=1000),
            batch_size=128,
            learning_rate=5e-4,
        )

        data = original.to_dict()
        restored = RunConfig.from_dict(data)

        assert restored.name == original.name
        assert restored.description == original.description
        assert len(restored.stages) == len(original.stages)
        assert restored.batch_size == original.batch_size
        assert restored.learning_rate == original.learning_rate

    def test_token_budget_completion_roundtrip(self):
        criteria = CompletionCriteria(
            mode="token_budget",
            target_nonpad_tokens=150_000_000,
        )

        restored = CompletionCriteria.from_dict(criteria.to_dict())

        assert restored.mode == "token_budget"
        assert restored.target_nonpad_tokens == 150_000_000

    def test_yaml_roundtrip(self):
        """Should roundtrip through to_yaml/from_yaml."""
        original = self.create_minimal_config()

        with tempfile.NamedTemporaryFile(mode="w", suffix=".yaml", delete=False) as f:
            yaml_path = Path(f.name)

        try:
            original.to_yaml(yaml_path)
            restored = RunConfig.from_yaml(yaml_path)

            assert restored.name == original.name
            assert restored.description == original.description
            assert len(restored.stages) == len(original.stages)
        finally:
            yaml_path.unlink()

    def test_stage20_bundle_yaml_loads_members(self):
        """Stage 20 bundled config should preserve sample/eval substages."""
        config = RunConfig.from_yaml("configs/runs/stage20_full.yaml")

        assert config.stage_ids == [
            "bundle.20.enumeration",
            "bundle.20.graphs",
            "bundle.20.proofs",
        ]
        assert config.get_sample_stages("bundle.20.enumeration") == [
            "20.1", "20.2", "20.3", "20.8", "20.9", "20.10",
        ]
        assert config.get_eval_stages("bundle.20.proofs") == [
            "20.13", "20.14", "20.15",
        ]

    @pytest.mark.parametrize(
        "config_path",
        [
            "configs/runs/stage6_bundled.yaml",
            "configs/runs/stage7_8_strategy_bundled.yaml",
            "configs/runs/stage9_11_geometry_bundled.yaml",
            "configs/runs/stage12_16_competition_bundled.yaml",
            "configs/runs/stage17_24_proof_bundled.yaml",
            "configs/runs/stage29_40_post_imo_bundled.yaml",
            "configs/runs/stage41_57_rounded_closure_bundled.yaml",
        ],
    )
    def test_new_bundle_yamls_load_real_member_stages(self, config_path):
        """New bundled configs should load and only reference real substages."""
        config = RunConfig.from_yaml(config_path)

        assert config.stages
        # A "bundled" config is allowed to carry solo stages alongside bundles:
        # stage6_bundled.yaml deliberately trains 6.22.3/6.22.4/6.22.5 on their
        # own (explicit multiplication / squaring / exact division) rather than
        # folding them into bundle.6.bridge_models. Require that the file is
        # actually doing bundling, and that any solo entry names a real
        # substage, so a typo'd stage_id still fails here.
        assert any(stage.is_bundle for stage in config.stages)
        assert all(
            stage.stage_id in SUBSTAGE_CONFIGS
            for stage in config.stages
            if not stage.is_bundle
        )
        for stage in config.stages:
            assert stage.sample_stages
            assert stage.eval_stages
            assert all(member in SUBSTAGE_CONFIGS for member in stage.sample_stages)
            assert all(member in SUBSTAGE_CONFIGS for member in stage.eval_stages)
