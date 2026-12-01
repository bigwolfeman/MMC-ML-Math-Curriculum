#!/usr/bin/env python3
"""
Tests for stage ID migration functionality.

Tests cover:
- LEGACY_STAGE_MAP completeness and correctness
- normalize_stage_id() conversion
- get_substage_config() backward compatibility
- migrate_checkpoint_stage_ids() checkpoint migration
"""

import json
import tempfile
from pathlib import Path

import pytest

from olympiad_data.curriculum.checkpoint import (
    migrate_checkpoint_stage_ids,
    save_curriculum_checkpoint,
)
from olympiad_data.curriculum.stages import (
    STAGE_CONFIGS,
    LEGACY_STAGE_MAP,
    SUBSTAGE_CONFIGS,
    get_substage_order,
    normalize_stage_id,
    get_substage_config,
)
from olympiad_data.curriculum.state import CurriculumState


class TestLegacyStageMap:
    """Tests for LEGACY_STAGE_MAP dictionary."""

    def test_stage_2_mapping(self):
        """Test that all stage 2 substages (2a-2zg) are mapped."""
        # Stage 2 has 32 substages (a-z minus n, plus za-zg)
        # Note: 2n was intentionally skipped in the original curriculum
        stage_2_mappings = {k: v for k, v in LEGACY_STAGE_MAP.items() if k.startswith("2") and not k.startswith("2.")}
        assert len(stage_2_mappings) == 32

        # Check specific mappings
        # Note: mappings account for skipped 2n
        assert LEGACY_STAGE_MAP["2a"] == "2.1"
        assert LEGACY_STAGE_MAP["2b"] == "2.2"
        assert LEGACY_STAGE_MAP["2z"] == "2.25"
        assert LEGACY_STAGE_MAP["2za"] == "2.26"
        assert LEGACY_STAGE_MAP["2zg"] == "2.32"

    def test_stage_3_mapping(self):
        """Test that all stage 3 substages (3a-3g) are mapped."""
        stage_3_mappings = {k: v for k, v in LEGACY_STAGE_MAP.items() if k.startswith("3") and not k.startswith("3.")}
        assert len(stage_3_mappings) == 7

        assert LEGACY_STAGE_MAP["3a"] == "3.1.1"
        assert LEGACY_STAGE_MAP["3g"] == "3.7.1"

    def test_stage_4_mapping(self):
        """Test that all stage 4 substages (4a-4f) are mapped."""
        stage_4_mappings = {k: v for k, v in LEGACY_STAGE_MAP.items() if k.startswith("4") and not k.startswith("4.")}
        assert len(stage_4_mappings) == 6

        assert LEGACY_STAGE_MAP["4a"] == "4.1"
        assert LEGACY_STAGE_MAP["4f"] == "4.6.1"

    def test_stage_5_mapping(self):
        """Test that all stage 5 substages (5a-5e) are mapped."""
        stage_5_mappings = {k: v for k, v in LEGACY_STAGE_MAP.items() if k.startswith("5")}
        assert len(stage_5_mappings) == 5

        assert LEGACY_STAGE_MAP["5a"] == "5.1.1"
        assert LEGACY_STAGE_MAP["5e"] == "5.5.1"

    def test_stage_6_mapping(self):
        """Test that all stage 6 substages (6a-6h) are mapped."""
        stage_6_mappings = {k: v for k, v in LEGACY_STAGE_MAP.items() if k.startswith("6")}
        assert len(stage_6_mappings) == 8

        assert LEGACY_STAGE_MAP["6a"] == "6.2.1"
        assert LEGACY_STAGE_MAP["6h"] == "6.6.3"

    def test_stage_7_mapping(self):
        """Test that all stage 7 substages (7a-7g) are mapped."""
        stage_7_mappings = {k: v for k, v in LEGACY_STAGE_MAP.items() if k.startswith("7")}
        assert len(stage_7_mappings) == 7

        assert LEGACY_STAGE_MAP["7a"] == "7.1"
        assert LEGACY_STAGE_MAP["7g"] == "7.7"

    def test_all_values_are_decimal_format(self):
        """Test that all mapped values use decimal format (N.M or N.M.P for sub-substages)."""
        for old_id, new_id in LEGACY_STAGE_MAP.items():
            assert "." in new_id, f"Mapped value {new_id} for {old_id} should use decimal format"
            parts = new_id.split(".")
            # Allow 2-4 parts (N.M, N.M.P, or N.M.P.Q for deep sub-substages like 3.15.3.1)
            assert len(parts) in (2, 3, 4), f"Mapped value {new_id} should have 1-3 decimal points"
            for i, part in enumerate(parts):
                assert part.isdigit(), f"Part {i} ({part}) of {new_id} should be numeric"


class TestNormalizeStageId:
    """Tests for normalize_stage_id() function."""

    def test_integer_stage_unchanged(self):
        """Test that integer stage IDs are returned unchanged."""
        assert normalize_stage_id(0) == 0
        assert normalize_stage_id(2) == 2
        assert normalize_stage_id(12) == 12

    def test_decimal_stage_unchanged(self):
        """Test that decimal format stage IDs are returned unchanged."""
        assert normalize_stage_id("2.1") == "2.1"
        assert normalize_stage_id("3.7") == "3.7.1"
        assert normalize_stage_id("7.7") == "7.7"

    def test_legacy_stage_conversion(self):
        """Test that legacy letter-based IDs are converted to decimal."""
        assert normalize_stage_id("2a") == "2.1"
        assert normalize_stage_id("2b") == "2.2"
        assert normalize_stage_id("3a") == "3.1.1"
        assert normalize_stage_id("7g") == "7.7"

    def test_unknown_stage_unchanged(self):
        """Test that unknown stage IDs are returned unchanged."""
        # This shouldn't happen in practice, but function should be defensive
        assert normalize_stage_id("99x") == "99x"

    def test_all_legacy_stages_normalize(self):
        """Test that all legacy stages in LEGACY_STAGE_MAP normalize correctly."""
        for old_id, expected_new_id in LEGACY_STAGE_MAP.items():
            assert normalize_stage_id(old_id) == expected_new_id


class TestGetSubstageConfig:
    """Tests for get_substage_config() backward compatibility wrapper."""

    def test_legacy_id_access(self):
        """Test that substage configs can be accessed with legacy IDs."""
        # These should work via backward compatibility
        config_2a = get_substage_config("2a")
        assert config_2a.stage_id == "2.1"
        assert config_2a.parent_stage == 2

    def test_decimal_id_access(self):
        """Test that substage configs can be accessed with decimal IDs."""
        config = get_substage_config("2.1")
        assert config.stage_id == "2.1"
        assert config.parent_stage == 2

    def test_legacy_and_decimal_same_config(self):
        """Test that legacy and decimal IDs return the same config."""
        config_legacy = get_substage_config("2a")
        config_decimal = get_substage_config("2.1")
        assert config_legacy is config_decimal

    def test_invalid_stage_raises(self):
        """Test that invalid stage IDs raise KeyError."""
        with pytest.raises(KeyError):
            get_substage_config("99.99")

    def test_all_legacy_stages_accessible(self):
        """Test that all legacy stages can be accessed."""
        for old_id in LEGACY_STAGE_MAP.keys():
            config = get_substage_config(old_id)
            assert config is not None
            assert config.stage_id in SUBSTAGE_CONFIGS


class TestSubstageConfigKeys:
    """Tests for SUBSTAGE_CONFIGS dictionary keys."""

    def test_all_keys_decimal_format(self):
        """Test that all keys in SUBSTAGE_CONFIGS use decimal format."""
        for stage_id in SUBSTAGE_CONFIGS.keys():
            if not isinstance(stage_id, int):
                # Skip special overfit stages
                if stage_id.startswith("overfit-"):
                    continue
                assert "." in stage_id, f"Substage ID {stage_id} should use decimal format"

    def test_no_letter_based_keys(self):
        """Test that no letter-based keys exist in SUBSTAGE_CONFIGS."""
        for stage_id in SUBSTAGE_CONFIGS.keys():
            if isinstance(stage_id, str):
                # Skip special overfit stages
                if stage_id.startswith("overfit-"):
                    continue
                # Should not contain letters after the first character
                assert not any(c.isalpha() for c in stage_id[1:]), \
                    f"Substage ID {stage_id} should not use letter-based format"

    def test_stage_id_field_matches_key(self):
        """Test that the stage_id field in each config matches its dictionary key."""
        for key, config in SUBSTAGE_CONFIGS.items():
            assert config.stage_id == key, \
                f"Config key {key} doesn't match stage_id field {config.stage_id}"


class TestOlympiadExpansionConfig:
    """Tests for the late olympiad expansion curriculum metadata."""

    def test_new_stage_configs_20_to_24_exist(self):
        expected_names = {
            20: "Combinatorics Strategy II",
            21: "Geometry Synthesis II",
            22: "Inequality and Functional Equation Proofs",
            23: "Number Theory Theorem Families",
            24: "ATOMS (Formal Proof-State Atoms)",
            25: "REFUTE (Contradiction / Refutation)",
            26: "DESCENT (Descent / Infinite Processes)",
            27: "GEO (Geometry Predicates)",
            28: "IMO-Style Multi-Lemma Proof Assembly",
        }
        for stage_num, name in expected_names.items():
            config = STAGE_CONFIGS[stage_num]
            assert config.stage_num == stage_num
            assert config.name == name
            assert config.max_steps >= config.min_steps

    def test_expanded_late_substages_are_present_and_ordered(self):
        required = (
            "12.9",
            "12.16",
            "13.16",
            "14.16",
            "15.18",
            "16.18",
            "17.15",
            "18.16",
            "19.18",
            "20.15",
            "21.15",
            "22.12",
            "23.12",
            "28.15",
        )
        order = get_substage_order()
        for stage_id in required:
            config = SUBSTAGE_CONFIGS[stage_id]
            assert config.parent_stage == int(stage_id.split(".", 1)[0])
            assert config.mastery_threshold == 0.96
            assert stage_id in order

        indices = [order.index(stage_id) for stage_id in required]
        assert indices == sorted(indices)


class TestCheckpointMigration:
    """Tests for migrate_checkpoint_stage_ids() function."""

    def create_test_checkpoint(self, stage_ids: list[str]) -> dict:
        """
        Create a test checkpoint with specified stage IDs.

        Args:
            stage_ids: List of stage IDs to include in checkpoint

        Returns:
            Checkpoint dictionary
        """
        checkpoint = {
            "version": 1,
            "timestamp": "2024-01-01T00:00:00",
            "current_stage": stage_ids[0] if stage_ids else "2a",
            "total_steps": 100,
            "graduations": [],
            "config": {
                "graduation_threshold": 0.95,
                "regression_threshold": 0.80,
                "min_samples": 50,
                "window_size": 100,
                "current_focus_pct": 0.70,
                "review_pct": 0.20,
                "preview_pct": 0.10,
                "max_stage": 12,
            },
            "stage_metrics": {},
        }

        # Add metrics for each stage
        for stage_id in stage_ids:
            checkpoint["stage_metrics"][stage_id] = {
                "stage": stage_id,
                "window": [1, 0, 1, 1, 0],
                "window_size": 100,
                "min_samples": 50,
                "total_recorded": 5,
                "total_correct": 3,
            }

        return checkpoint

    def test_dry_run_doesnt_modify_file(self):
        """Test that dry_run mode doesn't modify the checkpoint file."""
        with tempfile.TemporaryDirectory() as tmpdir:
            checkpoint_path = Path(tmpdir) / "checkpoint.json"

            # Create checkpoint with legacy IDs
            checkpoint = self.create_test_checkpoint(["2a", "2b", "2c"])
            with open(checkpoint_path, 'w') as f:
                json.dump(checkpoint, f)

            # Get original content
            original_content = checkpoint_path.read_text()

            # Run dry run
            report = migrate_checkpoint_stage_ids(
                checkpoint_path,
                dry_run=True,
            )

            # File should be unchanged
            assert checkpoint_path.read_text() == original_content

            # But report should show what would change
            assert report["migrated_count"] == 3
            assert "2a" in report["changes"]

    def test_migrate_legacy_stages(self):
        """Test migrating a checkpoint with legacy stage IDs."""
        with tempfile.TemporaryDirectory() as tmpdir:
            input_path = Path(tmpdir) / "input.json"
            output_path = Path(tmpdir) / "output.json"

            # Create checkpoint with legacy IDs
            checkpoint = self.create_test_checkpoint(["2a", "2b", "2c"])
            with open(input_path, 'w') as f:
                json.dump(checkpoint, f)

            # Migrate
            report = migrate_checkpoint_stage_ids(
                input_path,
                output_path,
            )

            # Check report
            assert report["migrated_count"] == 3
            assert report["changes"]["2a"] == "2.1"
            assert report["changes"]["2b"] == "2.2"
            assert report["changes"]["2c"] == "2.3"
            assert report["current_stage_migrated"]
            assert report["current_stage_change"] == ("2a", "2.1")

            # Check output file
            with open(output_path) as f:
                migrated = json.load(f)

            assert migrated["current_stage"] == "2.1"
            assert "2.1" in migrated["stage_metrics"]
            assert "2.2" in migrated["stage_metrics"]
            assert "2.3" in migrated["stage_metrics"]
            assert "2a" not in migrated["stage_metrics"]

    def test_migrate_in_place(self):
        """Test in-place migration."""
        with tempfile.TemporaryDirectory() as tmpdir:
            checkpoint_path = Path(tmpdir) / "checkpoint.json"

            # Create checkpoint with legacy IDs
            checkpoint = self.create_test_checkpoint(["2a", "2b"])
            with open(checkpoint_path, 'w') as f:
                json.dump(checkpoint, f)

            # Migrate in-place
            report = migrate_checkpoint_stage_ids(
                checkpoint_path,
                in_place=True,
            )

            # Check changes
            assert report["migrated_count"] == 2

            # Check file was updated
            with open(checkpoint_path) as f:
                migrated = json.load(f)

            assert migrated["current_stage"] == "2.1"
            assert "2.1" in migrated["stage_metrics"]
            assert "2.2" in migrated["stage_metrics"]

    def test_no_changes_needed(self):
        """Test checkpoint that already uses decimal IDs."""
        with tempfile.TemporaryDirectory() as tmpdir:
            checkpoint_path = Path(tmpdir) / "checkpoint.json"

            # Create checkpoint with decimal IDs
            checkpoint = self.create_test_checkpoint(["2.1", "2.2", "2.3"])
            with open(checkpoint_path, 'w') as f:
                json.dump(checkpoint, f)

            # Migrate
            report = migrate_checkpoint_stage_ids(
                checkpoint_path,
                dry_run=True,
            )

            # Should report no changes
            assert report["migrated_count"] == 0
            assert len(report["changes"]) == 0
            assert not report["current_stage_migrated"]

    def test_mixed_legacy_and_decimal(self):
        """Test checkpoint with both legacy and decimal IDs."""
        with tempfile.TemporaryDirectory() as tmpdir:
            checkpoint_path = Path(tmpdir) / "checkpoint.json"
            output_path = Path(tmpdir) / "output.json"

            # Create checkpoint with mixed IDs
            checkpoint = self.create_test_checkpoint(["2a", "2.2", "3a"])
            with open(checkpoint_path, 'w') as f:
                json.dump(checkpoint, f)

            # Migrate
            report = migrate_checkpoint_stage_ids(
                checkpoint_path,
                output_path,
            )

            # Should only migrate the legacy ones
            assert report["migrated_count"] == 2
            assert "2a" in report["changes"]
            assert "3a" in report["changes"]
            assert "2.2" not in report["changes"]

    def test_invalid_arguments_raise(self):
        """Test that invalid argument combinations raise errors."""
        with tempfile.TemporaryDirectory() as tmpdir:
            checkpoint_path = Path(tmpdir) / "checkpoint.json"
            output_path = Path(tmpdir) / "output.json"

            # Create dummy checkpoint
            checkpoint = self.create_test_checkpoint(["2a"])
            with open(checkpoint_path, 'w') as f:
                json.dump(checkpoint, f)

            # Both output_path and in_place should raise
            with pytest.raises(ValueError, match="both output_path and in_place"):
                migrate_checkpoint_stage_ids(
                    checkpoint_path,
                    output_path=output_path,
                    in_place=True,
                )

            # Neither output_path nor in_place (without dry_run) should raise
            with pytest.raises(ValueError, match="Must specify either"):
                migrate_checkpoint_stage_ids(
                    checkpoint_path,
                    output_path=None,
                    in_place=False,
                    dry_run=False,
                )

    def test_nonexistent_file_raises(self):
        """Test that nonexistent input file raises FileNotFoundError."""
        with pytest.raises(FileNotFoundError):
            migrate_checkpoint_stage_ids(
                Path("/nonexistent/checkpoint.json"),
                dry_run=True,
            )
