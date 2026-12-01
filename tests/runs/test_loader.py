"""
Tests for olympiad_data.runs.loader

Test coverage:
- Config path resolution in standard locations
- CLI override merging
- RunConfig loading with overrides
- Argparse integration helpers
"""

import argparse
import tempfile
from pathlib import Path

import pytest
import yaml

from olympiad_data.runs import (
    RunConfig,
    CompletionCriteria,
    CheckpointStrategy,
    StageSpec,
)
from olympiad_data.runs.loader import (
    resolve_config_path,
    load_run_config,
    merge_cli_overrides,
    add_run_arguments,
    build_cli_overrides,
)


# =============================================================================
# Test resolve_config_path
# =============================================================================

class TestResolveConfigPath:
    """Test config path resolution logic."""

    def test_resolve_exact_path(self, tmp_path):
        """Should resolve exact file path."""
        config_file = tmp_path / "my_config.yaml"
        config_file.write_text("name: test")

        resolved = resolve_config_path(str(config_file))
        assert resolved == config_file.resolve()

    def test_resolve_with_yaml_extension(self, tmp_path):
        """Should add .yaml extension if missing."""
        config_file = tmp_path / "my_config.yaml"
        config_file.write_text("name: test")

        # Pass path without extension
        resolved = resolve_config_path(str(tmp_path / "my_config"))
        assert resolved == config_file.resolve()

    def test_resolve_in_configs_runs(self, tmp_path, monkeypatch):
        """Should find config in configs/runs/ directory."""
        monkeypatch.chdir(tmp_path)

        configs_runs = tmp_path / "configs" / "runs"
        configs_runs.mkdir(parents=True)

        config_file = configs_runs / "stage2_debug.yaml"
        config_file.write_text("name: test")

        # Should find by name
        resolved = resolve_config_path("stage2_debug")
        assert resolved == config_file.resolve()

    def test_resolve_in_configs(self, tmp_path, monkeypatch):
        """Should find config in configs/ directory."""
        monkeypatch.chdir(tmp_path)

        configs = tmp_path / "configs"
        configs.mkdir(parents=True)

        config_file = configs / "my_config.yaml"
        config_file.write_text("name: test")

        # Should find by name (when not in configs/runs/)
        resolved = resolve_config_path("my_config")
        assert resolved == config_file.resolve()

    def test_resolve_in_current_dir(self, tmp_path, monkeypatch):
        """Should find config in current directory."""
        monkeypatch.chdir(tmp_path)

        config_file = tmp_path / "local_config.yaml"
        config_file.write_text("name: test")

        resolved = resolve_config_path("local_config")
        assert resolved == config_file.resolve()

    def test_resolve_with_custom_search_paths(self, tmp_path):
        """Should find config in custom search paths."""
        custom_dir = tmp_path / "custom_configs"
        custom_dir.mkdir()

        config_file = custom_dir / "my_config.yaml"
        config_file.write_text("name: test")

        resolved = resolve_config_path(
            "my_config",
            search_paths=[custom_dir],
        )
        assert resolved == config_file.resolve()

    def test_resolve_priority_order(self, tmp_path, monkeypatch):
        """Should respect search priority order."""
        monkeypatch.chdir(tmp_path)

        # Create config in multiple locations
        exact = tmp_path / "config.yaml"
        exact.write_text("exact: true")

        configs_runs = tmp_path / "configs" / "runs"
        configs_runs.mkdir(parents=True)
        (configs_runs / "config.yaml").write_text("configs_runs: true")

        # Exact path should win
        resolved = resolve_config_path(str(exact))
        assert resolved == exact.resolve()
        assert yaml.safe_load(resolved.read_text()) == {"exact": True}

    def test_resolve_not_found(self, tmp_path, monkeypatch):
        """Should raise FileNotFoundError if config not found."""
        monkeypatch.chdir(tmp_path)

        with pytest.raises(FileNotFoundError) as exc_info:
            resolve_config_path("nonexistent")

        error_msg = str(exc_info.value)
        assert "nonexistent" in error_msg
        assert "Tried:" in error_msg

    def test_resolve_yml_extension(self, tmp_path):
        """Should handle .yml extension."""
        config_file = tmp_path / "my_config.yml"
        config_file.write_text("name: test")

        resolved = resolve_config_path(str(config_file))
        assert resolved == config_file.resolve()


# =============================================================================
# Test merge_cli_overrides
# =============================================================================

class TestMergeCliOverrides:
    """Test CLI override merging logic."""

    def test_merge_batch_size(self):
        """Should override batch_size."""
        config_data = {"name": "test", "batch_size": 32}
        overrides = {"batch_size": 64}

        result = merge_cli_overrides(config_data, overrides)

        assert result["batch_size"] == 64
        assert result is config_data  # Modified in-place

    def test_merge_learning_rate(self):
        """Should override learning_rate."""
        config_data = {"name": "test", "learning_rate": 1e-3}
        overrides = {"learning_rate": 1e-4}

        result = merge_cli_overrides(config_data, overrides)

        assert result["learning_rate"] == 1e-4

    def test_merge_eval_every(self):
        """Should override eval_every."""
        config_data = {"name": "test", "eval_every": 1000}
        overrides = {"eval_every": 500}

        result = merge_cli_overrides(config_data, overrides)

        assert result["eval_every"] == 500

    def test_merge_multiple_overrides(self):
        """Should apply multiple overrides."""
        config_data = {
            "name": "test",
            "batch_size": 32,
            "learning_rate": 1e-3,
            "eval_every": 1000,
        }
        overrides = {
            "batch_size": 64,
            "learning_rate": 1e-4,
            "eval_every": 500,
        }

        result = merge_cli_overrides(config_data, overrides)

        assert result["batch_size"] == 64
        assert result["learning_rate"] == 1e-4
        assert result["eval_every"] == 500

    def test_merge_none_overrides_ignored(self):
        """Should ignore None override values."""
        config_data = {"name": "test", "batch_size": 32}
        overrides = {"batch_size": None, "learning_rate": None}

        result = merge_cli_overrides(config_data, overrides)

        # Original values should be unchanged
        assert result["batch_size"] == 32
        assert "learning_rate" not in result

    def test_merge_adds_new_keys(self):
        """Should add new keys not in original config."""
        config_data = {"name": "test"}
        overrides = {"batch_size": 64, "learning_rate": 1e-4}

        result = merge_cli_overrides(config_data, overrides)

        assert result["batch_size"] == 64
        assert result["learning_rate"] == 1e-4

    def test_merge_preserves_other_keys(self):
        """Should preserve keys not in overrides."""
        config_data = {
            "name": "test",
            "description": "Test config",
            "batch_size": 32,
            "mode": "mixed",
        }
        overrides = {"batch_size": 64}

        result = merge_cli_overrides(config_data, overrides)

        assert result["name"] == "test"
        assert result["description"] == "Test config"
        assert result["mode"] == "mixed"
        assert result["batch_size"] == 64

    def test_merge_empty_overrides(self):
        """Should handle empty override dict."""
        config_data = {"name": "test", "batch_size": 32}
        overrides = {}

        result = merge_cli_overrides(config_data, overrides)

        assert result == config_data


# =============================================================================
# Test load_run_config
# =============================================================================

class TestLoadRunConfig:
    """Test RunConfig loading with overrides."""

    def create_test_config(self, path: Path) -> None:
        """Helper to create a test config file."""
        config_data = {
            "name": "test_config",
            "description": "Test configuration",
            "default_completion": {
                "mode": "steps",
                "max_steps": 1000,
            },
            "default_checkpoint": {
                "mode": "on_complete",
            },
            "default_difficulty": 0.5,
            "batch_size": 32,
            "learning_rate": 1e-3,
            "eval_every": 100,
            "stages": [
                {
                    "stage_id": "2.1",
                    "description": "Test stage 1",
                },
                {
                    "stage_id": "2.2",
                    "description": "Test stage 2",
                },
            ],
        }
        path.parent.mkdir(parents=True, exist_ok=True)
        with open(path, "w") as f:
            yaml.dump(config_data, f)

    def test_load_by_path(self, tmp_path):
        """Should load config from exact path."""
        config_file = tmp_path / "test.yaml"
        self.create_test_config(config_file)

        config = load_run_config(str(config_file))

        assert config.name == "test_config"
        assert config.batch_size == 32
        assert config.learning_rate == 1e-3
        assert config.eval_every == 100
        assert len(config.stages) == 2

    def test_load_by_name(self, tmp_path, monkeypatch):
        """Should load config from configs/runs/ by name."""
        monkeypatch.chdir(tmp_path)

        config_file = tmp_path / "configs" / "runs" / "test_config.yaml"
        self.create_test_config(config_file)

        config = load_run_config("test_config")

        assert config.name == "test_config"

    def test_load_with_batch_size_override(self, tmp_path):
        """Should apply batch_size override."""
        config_file = tmp_path / "test.yaml"
        self.create_test_config(config_file)

        overrides = {"batch_size": 64}
        config = load_run_config(str(config_file), overrides=overrides)

        assert config.batch_size == 64
        assert config.learning_rate == 1e-3  # Unchanged

    def test_load_with_learning_rate_override(self, tmp_path):
        """Should apply learning_rate override."""
        config_file = tmp_path / "test.yaml"
        self.create_test_config(config_file)

        overrides = {"learning_rate": 5e-4}
        config = load_run_config(str(config_file), overrides=overrides)

        assert config.learning_rate == 5e-4
        assert config.batch_size == 32  # Unchanged

    def test_load_with_eval_every_override(self, tmp_path):
        """Should apply eval_every override."""
        config_file = tmp_path / "test.yaml"
        self.create_test_config(config_file)

        overrides = {"eval_every": 50}
        config = load_run_config(str(config_file), overrides=overrides)

        assert config.eval_every == 50

    def test_load_with_multiple_overrides(self, tmp_path):
        """Should apply multiple overrides."""
        config_file = tmp_path / "test.yaml"
        self.create_test_config(config_file)

        overrides = {
            "batch_size": 128,
            "learning_rate": 2e-4,
            "eval_every": 200,
        }
        config = load_run_config(str(config_file), overrides=overrides)

        assert config.batch_size == 128
        assert config.learning_rate == 2e-4
        assert config.eval_every == 200

    def test_load_with_custom_search_paths(self, tmp_path):
        """Should use custom search paths."""
        custom_dir = tmp_path / "custom"
        custom_dir.mkdir()
        config_file = custom_dir / "test.yaml"
        self.create_test_config(config_file)

        config = load_run_config("test", search_paths=[custom_dir])

        assert config.name == "test_config"

    def test_load_invalid_yaml(self, tmp_path):
        """Should raise error on invalid YAML."""
        config_file = tmp_path / "invalid.yaml"
        config_file.write_text("invalid: yaml: content: {")

        with pytest.raises(yaml.YAMLError):
            load_run_config(str(config_file))

    def test_load_invalid_config(self, tmp_path):
        """Should raise error on invalid config structure."""
        config_file = tmp_path / "invalid.yaml"
        config_data = {
            "name": "test",
            # Missing required fields
        }
        with open(config_file, "w") as f:
            yaml.dump(config_data, f)

        with pytest.raises((ValueError, TypeError, KeyError)):
            load_run_config(str(config_file))


# =============================================================================
# Test add_run_arguments
# =============================================================================

class TestAddRunArguments:
    """Test argparse integration."""

    def test_add_basic_arguments(self):
        """Should add basic run arguments."""
        parser = argparse.ArgumentParser()
        add_run_arguments(parser, include_overrides=False)

        args = parser.parse_args(["--run", "test_config"])

        assert args.run == "test_config"

    def test_add_stage_slicing_arguments(self):
        """Should add stage slicing arguments."""
        parser = argparse.ArgumentParser()
        add_run_arguments(parser, include_overrides=False)

        args = parser.parse_args([
            "--run", "test_config",
            "--start-stage", "2.5",
            "--end-stage", "2.10",
        ])

        assert args.start_stage == "2.5"
        assert args.end_stage == "2.10"

    def test_add_override_arguments(self):
        """Should add override arguments when include_overrides=True."""
        parser = argparse.ArgumentParser()
        add_run_arguments(parser, include_overrides=True)

        args = parser.parse_args([
            "--run", "test_config",
            "--batch-size", "64",
            "--learning-rate", "1e-4",
            "--eval-every", "500",
        ])

        assert args.batch_size == 64
        assert args.learning_rate == 1e-4
        assert args.eval_every == 500

    def test_no_override_arguments(self):
        """Should not add override arguments when include_overrides=False."""
        parser = argparse.ArgumentParser()
        add_run_arguments(parser, include_overrides=False)

        # These should fail
        with pytest.raises(SystemExit):
            parser.parse_args([
                "--run", "test_config",
                "--batch-size", "64",
            ])

    def test_optional_run_argument(self):
        """Should have optional --run argument (for compatibility with train_olympiad.py legacy mode)."""
        parser = argparse.ArgumentParser()
        add_run_arguments(parser)

        # Should not raise - --run is optional
        args = parser.parse_args([])
        assert args.run is None

    def test_returns_parser(self):
        """Should return the parser for chaining."""
        parser = argparse.ArgumentParser()
        result = add_run_arguments(parser)

        assert result is parser


# =============================================================================
# Test build_cli_overrides
# =============================================================================

class TestBuildCliOverrides:
    """Test override dict building from argparse namespace."""

    def test_build_batch_size(self):
        """Should extract batch_size override."""
        args = argparse.Namespace(
            run="test",
            batch_size=64,
            learning_rate=None,
            eval_every=None,
        )

        overrides = build_cli_overrides(args)

        assert overrides == {"batch_size": 64}

    def test_build_learning_rate(self):
        """Should extract learning_rate override."""
        args = argparse.Namespace(
            run="test",
            batch_size=None,
            learning_rate=1e-4,
            eval_every=None,
        )

        overrides = build_cli_overrides(args)

        assert overrides == {"learning_rate": 1e-4}

    def test_build_eval_every(self):
        """Should extract eval_every override."""
        args = argparse.Namespace(
            run="test",
            batch_size=None,
            learning_rate=None,
            eval_every=500,
        )

        overrides = build_cli_overrides(args)

        assert overrides == {"eval_every": 500}

    def test_build_multiple_overrides(self):
        """Should extract multiple overrides."""
        args = argparse.Namespace(
            run="test",
            batch_size=128,
            learning_rate=2e-4,
            eval_every=200,
        )

        overrides = build_cli_overrides(args)

        assert overrides == {
            "batch_size": 128,
            "learning_rate": 2e-4,
            "eval_every": 200,
        }

    def test_build_with_stage_slicing(self):
        """Should extract stage slicing parameters."""
        args = argparse.Namespace(
            run="test",
            start_stage="2.5",
            end_stage="2.10",
            batch_size=None,
            learning_rate=None,
            eval_every=None,
        )

        overrides = build_cli_overrides(args)

        assert overrides == {
            "start_stage": "2.5",
            "end_stage": "2.10",
        }

    def test_build_none_values_excluded(self):
        """Should exclude None values from overrides."""
        args = argparse.Namespace(
            run="test",
            batch_size=None,
            learning_rate=None,
            eval_every=None,
        )

        overrides = build_cli_overrides(args)

        assert overrides == {}

    def test_build_missing_attributes(self):
        """Should handle missing attributes gracefully."""
        # Args without some attributes
        args = argparse.Namespace(run="test")

        overrides = build_cli_overrides(args)

        assert overrides == {}

    def test_build_mixed_values(self):
        """Should handle mix of None and non-None values."""
        args = argparse.Namespace(
            run="test",
            batch_size=64,
            learning_rate=None,
            eval_every=500,
            start_stage=None,
            end_stage="2.10",
        )

        overrides = build_cli_overrides(args)

        assert overrides == {
            "batch_size": 64,
            "eval_every": 500,
            "end_stage": "2.10",
        }


# =============================================================================
# Integration Tests
# =============================================================================

class TestLoaderIntegration:
    """Integration tests combining multiple loader functions."""

    def create_test_config(self, path: Path) -> None:
        """Helper to create a test config file."""
        config_data = {
            "name": "integration_test",
            "description": "Integration test configuration",
            "default_completion": {
                "mode": "steps",
                "max_steps": 1000,
            },
            "default_checkpoint": {
                "mode": "interval",
                "interval_steps": 100,
            },
            "batch_size": 32,
            "learning_rate": 1e-3,
            "eval_every": 100,
            "stages": [
                {"stage_id": "2.1", "description": "Stage 1"},
                {"stage_id": "2.2", "description": "Stage 2"},
                {"stage_id": "2.3", "description": "Stage 3"},
            ],
        }
        path.parent.mkdir(parents=True, exist_ok=True)
        with open(path, "w") as f:
            yaml.dump(config_data, f)

    def test_full_workflow_with_overrides(self, tmp_path, monkeypatch):
        """Test complete workflow: parse args -> build overrides -> load config."""
        monkeypatch.chdir(tmp_path)

        # Create config
        config_file = tmp_path / "configs" / "runs" / "test.yaml"
        self.create_test_config(config_file)

        # Create parser
        parser = argparse.ArgumentParser()
        add_run_arguments(parser, include_overrides=True)

        # Parse args
        args = parser.parse_args([
            "--run", "test",
            "--batch-size", "64",
            "--learning-rate", "5e-4",
            "--start-stage", "2.2",
        ])

        # Build overrides
        overrides = build_cli_overrides(args)

        # Load config
        config = load_run_config(args.run, overrides=overrides)

        # Verify overrides applied
        assert config.batch_size == 64
        assert config.learning_rate == 5e-4
        assert config.eval_every == 100  # Unchanged

        # Verify start/end stage in overrides (for later slicing)
        assert overrides["start_stage"] == "2.2"

    def test_workflow_without_overrides(self, tmp_path, monkeypatch):
        """Test workflow without any overrides."""
        monkeypatch.chdir(tmp_path)

        # Create config
        config_file = tmp_path / "configs" / "runs" / "test.yaml"
        self.create_test_config(config_file)

        # Create parser
        parser = argparse.ArgumentParser()
        add_run_arguments(parser, include_overrides=True)

        # Parse args
        args = parser.parse_args(["--run", "test"])

        # Build overrides
        overrides = build_cli_overrides(args)

        # Load config
        config = load_run_config(args.run, overrides=overrides)

        # Verify defaults preserved
        assert config.batch_size == 32
        assert config.learning_rate == 1e-3
        assert config.eval_every == 100
