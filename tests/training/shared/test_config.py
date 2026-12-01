"""
tests/training/shared/test_config.py
======================================

Behavioral baseline tests for the ``load_config`` function in
train_olympiad.py.

These tests lock in the EXISTING behavior of config loading so refactoring
does not accidentally change how the training script reads its YAML files.

Key behaviors this tests verifies:

1. Valid YAML files are loaded and returned as a flat dict.
2. Nested YAML sections are flattened with their field names merged into the
   top-level dict (except ``curriculum_*`` and ``wandb_*`` and
   ``tokenizer_*`` which receive a prefix).
3. A path to a non-existent file returns an empty dict (NOT a raised
   exception) — this matches the current implementation.
4. The loaded config for the real ``olympiad_120m.yaml`` has expected keys
   and sane values.
"""

import sys
import tempfile
from pathlib import Path

import pytest
import yaml

# ---------------------------------------------------------------------------
# Make src/ importable when running pytest from the repo root
# ---------------------------------------------------------------------------
_SRC = Path(__file__).parent.parent.parent.parent / "src"
if str(_SRC) not in sys.path:
    sys.path.insert(0, str(_SRC))

from train_olympiad import load_config  # noqa: E402

# Absolute path to the real config so tests are location-independent
_REAL_CONFIG = Path(__file__).parent.parent.parent.parent / "configs" / "olympiad_120m.yaml"


# ===========================================================================
# Fixtures
# ===========================================================================


@pytest.fixture(scope="session")
def real_flat_config() -> dict:
    """Load the actual configs/olympiad_120m.yaml once for the whole session."""
    return load_config(str(_REAL_CONFIG))


# ===========================================================================
# Tests
# ===========================================================================


class TestLoadValidConfig:
    """Verify that a well-formed YAML file loads into a dict with the right keys."""

    def test_load_valid_config_returns_dict(self, real_flat_config: dict):
        """load_config on a valid file returns a non-empty dict."""
        assert isinstance(real_flat_config, dict)
        assert len(real_flat_config) > 0

    def test_model_keys_present(self, real_flat_config: dict):
        """
        Model architecture keys from the ``model:`` section should appear
        at the top level (no prefix) after flattening.
        """
        required_model_keys = ["vocab_size", "d_model", "n_heads", "n_layers", "d_ff"]
        for key in required_model_keys:
            assert key in real_flat_config, (
                f"Expected model key '{key}' in flat config, but it is missing. "
                f"Available keys (first 20): {sorted(real_flat_config.keys())[:20]}"
            )

    def test_training_keys_present(self, real_flat_config: dict):
        """Training section keys are merged at the top level."""
        required_training_keys = ["learning_rate", "batch_size", "max_steps", "warmup_steps"]
        for key in required_training_keys:
            assert key in real_flat_config, f"Expected training key '{key}' missing from flat config"

    def test_checkpointing_keys_present(self, real_flat_config: dict):
        """Checkpointing section keys are merged at the top level."""
        assert "checkpoint_dir" in real_flat_config
        assert "save_every" in real_flat_config

    def test_logging_keys_present(self, real_flat_config: dict):
        """Logging section keys are merged at the top level."""
        assert "log_every" in real_flat_config
        assert "eval_every" in real_flat_config


class TestLoadMissingFile:
    """Verify behavior when the config path does not exist."""

    def test_load_missing_file_returns_empty_dict(self):
        """
        Loading a non-existent file returns {} rather than raising an error.

        This matches the current implementation which guards with
        ``if os.path.exists(config_path):``.
        """
        result = load_config("/nonexistent/path/that/does/not/exist.yaml")
        assert result == {}, (
            f"Expected empty dict for missing file, got: {result!r}"
        )

    def test_load_missing_file_is_dict(self):
        """Return type is always dict, even for a missing file."""
        result = load_config("/tmp/__olympiad_ai_test_missing_config__.yaml")
        assert isinstance(result, dict)


class TestNestedFlattening:
    """Verify the section-specific flattening logic."""

    def _write_yaml(self, tmp_path: Path, content: dict) -> str:
        """Write a YAML file and return its path as string."""
        p = tmp_path / "config.yaml"
        p.write_text(yaml.dump(content))
        return str(p)

    def test_model_section_flattened_without_prefix(self, tmp_path: Path):
        """
        Fields inside ``model:`` appear at top level with no prefix.
        """
        config_file = self._write_yaml(tmp_path, {
            "model": {"d_model": 128, "n_heads": 4}
        })
        result = load_config(config_file)
        assert result.get("d_model") == 128
        assert result.get("n_heads") == 4

    def test_training_section_flattened_without_prefix(self, tmp_path: Path):
        """Fields inside ``training:`` appear at top level with no prefix."""
        config_file = self._write_yaml(tmp_path, {
            "training": {"learning_rate": 3e-4, "batch_size": 8}
        })
        result = load_config(config_file)
        assert result.get("learning_rate") == pytest.approx(3e-4)
        assert result.get("batch_size") == 8

    def test_curriculum_section_gets_prefix(self, tmp_path: Path):
        """
        Fields inside ``curriculum:`` are stored with the ``curriculum_`` prefix
        to avoid clashing with model keys like ``window_size``.
        """
        config_file = self._write_yaml(tmp_path, {
            "curriculum": {"start_stage": 2, "window_size": 600}
        })
        result = load_config(config_file)
        # Prefixed access should work
        assert result.get("curriculum_start_stage") == 2
        assert result.get("curriculum_window_size") == 600
        # Unprefixed access should NOT return the curriculum value
        assert result.get("start_stage") is None
        assert result.get("window_size") is None

    def test_wandb_section_gets_prefix(self, tmp_path: Path):
        """Fields inside ``wandb:`` are stored with the ``wandb_`` prefix."""
        config_file = self._write_yaml(tmp_path, {
            "wandb": {"project": "my-project", "tags": ["test"]}
        })
        result = load_config(config_file)
        assert result.get("wandb_project") == "my-project"
        assert result.get("wandb_tags") == ["test"]

    def test_tokenizer_section_gets_prefix(self, tmp_path: Path):
        """Fields inside ``tokenizer:`` are stored with the ``tokenizer_`` prefix."""
        config_file = self._write_yaml(tmp_path, {
            "tokenizer": {"base": "bigcode/starcoder2-15b"}
        })
        result = load_config(config_file)
        assert result.get("tokenizer_base") == "bigcode/starcoder2-15b"

    def test_teacher_forcing_section_flattened_without_prefix(self, tmp_path: Path):
        """Fields inside ``teacher_forcing:`` appear at top level."""
        config_file = self._write_yaml(tmp_path, {
            "teacher_forcing": {"max_grad_norm": 0.5, "enabled": True}
        })
        result = load_config(config_file)
        assert result.get("max_grad_norm") == pytest.approx(0.5)
        assert result.get("enabled") is True

    def test_professor_forcing_section_raises_value_error(self, tmp_path: Path):
        """A config that still carries ``professor_forcing:`` is rejected.

        The block was renamed to ``teacher_forcing:``; a config file that
        still uses the old name must not be silently ignored, so
        ``load_config`` raises ``ValueError`` naming the rename.
        """
        config_file = self._write_yaml(tmp_path, {
            "professor_forcing": {"enabled": True}
        })
        with pytest.raises(ValueError, match="teacher_forcing"):
            load_config(config_file)

    def test_empty_yaml_returns_empty_dict(self, tmp_path: Path):
        """An empty YAML file produces an empty dict."""
        config_file = tmp_path / "empty.yaml"
        config_file.write_text("")
        result = load_config(str(config_file))
        assert result == {}

    def test_unknown_sections_are_ignored(self, tmp_path: Path):
        """
        Sections not handled by load_config (e.g. a custom ``foo:`` section)
        are silently ignored — only the known sections are merged.
        """
        config_file = self._write_yaml(tmp_path, {
            "model": {"d_model": 64},
            "custom_section": {"my_key": "my_value"},
        })
        result = load_config(config_file)
        assert result.get("d_model") == 64
        # custom_section is not handled, so its keys should NOT appear
        assert "my_key" not in result
        assert "custom_section" not in result


class TestConfigHasExpectedValues:
    """Verify the real olympiad_120m.yaml contains sane, expected values."""

    def test_d_model_positive(self, real_flat_config: dict):
        """d_model must be a positive integer."""
        assert real_flat_config["d_model"] > 0
        assert isinstance(real_flat_config["d_model"], int)

    def test_n_layers_positive(self, real_flat_config: dict):
        """n_layers must be a positive integer."""
        assert real_flat_config["n_layers"] > 0
        assert isinstance(real_flat_config["n_layers"], int)

    def test_n_heads_divides_d_model(self, real_flat_config: dict):
        """n_heads must evenly divide d_model for multi-head attention."""
        d_model = real_flat_config["d_model"]
        n_heads = real_flat_config["n_heads"]
        assert d_model % n_heads == 0, (
            f"n_heads={n_heads} does not evenly divide d_model={d_model}"
        )

    def test_vocab_size_reasonable(self, real_flat_config: dict):
        """
        vocab_size should be 49169 (StarCoder2 base + 17 special tokens).
        """
        assert real_flat_config["vocab_size"] == 49169

    def test_learning_rate_is_positive(self, real_flat_config: dict):
        """
        Learning rate must be a positive numeric value.

        Note: PyYAML parses ``1e-4`` as a string (not a float) because it lacks
        a decimal point.  The training script accepts either form, so we only
        assert that it is positive when coerced to float rather than checking
        the Python type directly.
        """
        lr = real_flat_config["learning_rate"]
        assert float(lr) > 0.0, f"learning_rate={lr!r} must be positive"

    def test_warmup_steps_positive(self, real_flat_config: dict):
        """warmup_steps must be a positive integer."""
        assert real_flat_config["warmup_steps"] > 0

    def test_max_steps_greater_than_warmup(self, real_flat_config: dict):
        """max_steps must exceed warmup_steps for decay to occur."""
        assert real_flat_config["max_steps"] > real_flat_config["warmup_steps"]

    def test_curriculum_prefix_keys_accessible(self, real_flat_config: dict):
        """Curriculum keys should be accessible via the curriculum_ prefix."""
        assert "curriculum_start_stage" in real_flat_config
        assert "curriculum_graduation_threshold" in real_flat_config

    def test_wandb_project_is_string(self, real_flat_config: dict):
        """wandb_project must be a non-empty string."""
        project = real_flat_config.get("wandb_project")
        assert isinstance(project, str) and len(project) > 0
