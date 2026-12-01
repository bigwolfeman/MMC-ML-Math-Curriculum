"""
tests.generators.test_config_types
==================================

Unit tests for olympiad_data.generators.config.types module.

Tests cover:
- OperandShape: validation, key property, commuted() method, value_range()
- ShapeMatrix: validation, get_all_variants(), total_variants property
- DifficultyTier: validation, threshold ordering
- StageConfig: validation, get_shape_variants(), get_params_for_difficulty()
"""

import sys
import types
from pathlib import Path

import pytest

# Add src to path for imports
PROJECT_ROOT = Path(__file__).parent.parent.parent
sys.path.insert(0, str(PROJECT_ROOT / "src"))

# Import core types first (clean import, no generator conflicts)
from olympiad_data.core.types import Domain

# Create namespace modules to prevent generators __init__.py from running
# This allows us to import config.types directly without triggering all
# generator registrations which have conflicts in the current codebase
GENERATORS_PATH = str(PROJECT_ROOT / "src" / "olympiad_data" / "generators")
CONFIG_PATH = str(PROJECT_ROOT / "src" / "olympiad_data" / "generators" / "config")

if "olympiad_data.generators" not in sys.modules:
    generators_module = types.ModuleType("olympiad_data.generators")
    generators_module.__path__ = [GENERATORS_PATH]  # type: ignore
    sys.modules["olympiad_data.generators"] = generators_module

if "olympiad_data.generators.config" not in sys.modules:
    config_module = types.ModuleType("olympiad_data.generators.config")
    config_module.__path__ = [CONFIG_PATH]  # type: ignore
    sys.modules["olympiad_data.generators.config"] = config_module

# Now we can safely import types.py
from olympiad_data.generators.config.types import (
    OperandShape,
    ShapeMatrix,
    DifficultyTier,
    StageConfig,
)


class TestOperandShape:
    """Tests for OperandShape dataclass."""

    # --- Basic Construction ---

    def test_valid_construction(self):
        """Test valid OperandShape construction."""
        shape = OperandShape(4, 3)
        assert shape.a_digits == 4
        assert shape.b_digits == 3

    def test_equal_digits(self):
        """Test OperandShape with equal digit counts."""
        shape = OperandShape(5, 5)
        assert shape.a_digits == 5
        assert shape.b_digits == 5

    def test_boundary_values(self):
        """Test boundary values (1 and 10 digits)."""
        shape_min = OperandShape(1, 1)
        assert shape_min.a_digits == 1
        assert shape_min.b_digits == 1

        shape_max = OperandShape(10, 10)
        assert shape_max.a_digits == 10
        assert shape_max.b_digits == 10

        shape_mixed = OperandShape(1, 10)
        assert shape_mixed.a_digits == 1
        assert shape_mixed.b_digits == 10

    # --- Validation Errors ---

    def test_a_digits_too_small(self):
        """Test that a_digits < 1 raises ValueError."""
        with pytest.raises(ValueError, match="a_digits must be 1-10, got 0"):
            OperandShape(0, 3)

    def test_a_digits_too_large(self):
        """Test that a_digits > 10 raises ValueError."""
        with pytest.raises(ValueError, match="a_digits must be 1-10, got 11"):
            OperandShape(11, 3)

    def test_b_digits_too_small(self):
        """Test that b_digits < 1 raises ValueError."""
        with pytest.raises(ValueError, match="b_digits must be 1-10, got 0"):
            OperandShape(3, 0)

    def test_b_digits_too_large(self):
        """Test that b_digits > 10 raises ValueError."""
        with pytest.raises(ValueError, match="b_digits must be 1-10, got 11"):
            OperandShape(3, 11)

    def test_negative_digits(self):
        """Test that negative digit counts raise ValueError."""
        with pytest.raises(ValueError, match="a_digits must be 1-10, got -1"):
            OperandShape(-1, 3)
        with pytest.raises(ValueError, match="b_digits must be 1-10, got -5"):
            OperandShape(3, -5)

    def test_a_digits_type_error(self):
        """Test that non-int a_digits raises TypeError."""
        with pytest.raises(TypeError, match="a_digits must be int, got str"):
            OperandShape("4", 3)  # type: ignore
        with pytest.raises(TypeError, match="a_digits must be int, got float"):
            OperandShape(4.0, 3)  # type: ignore

    def test_b_digits_type_error(self):
        """Test that non-int b_digits raises TypeError."""
        with pytest.raises(TypeError, match="b_digits must be int, got str"):
            OperandShape(4, "3")  # type: ignore
        with pytest.raises(TypeError, match="b_digits must be int, got float"):
            OperandShape(4, 3.5)  # type: ignore

    # --- Key Property ---

    def test_key_format(self):
        """Test key property returns correct format."""
        assert OperandShape(4, 3).key == "4x3"
        assert OperandShape(1, 1).key == "1x1"
        assert OperandShape(10, 10).key == "10x10"
        assert OperandShape(7, 2).key == "7x2"

    def test_key_asymmetric(self):
        """Test key distinguishes operand order."""
        shape1 = OperandShape(4, 3)
        shape2 = OperandShape(3, 4)
        assert shape1.key != shape2.key
        assert shape1.key == "4x3"
        assert shape2.key == "3x4"

    # --- Commuted Method ---

    def test_commuted_swaps_digits(self):
        """Test commuted() swaps a_digits and b_digits."""
        original = OperandShape(4, 3)
        commuted = original.commuted()
        assert commuted.a_digits == 3
        assert commuted.b_digits == 4
        assert commuted.key == "3x4"

    def test_commuted_equal_digits(self):
        """Test commuted() with equal digits returns equivalent shape."""
        original = OperandShape(5, 5)
        commuted = original.commuted()
        assert commuted.a_digits == 5
        assert commuted.b_digits == 5
        assert original == commuted

    def test_commuted_is_involution(self):
        """Test that commuting twice returns the original."""
        original = OperandShape(4, 3)
        double_commuted = original.commuted().commuted()
        assert double_commuted == original

    def test_commuted_creates_new_instance(self):
        """Test that commuted() returns a new object."""
        original = OperandShape(4, 3)
        commuted = original.commuted()
        assert original is not commuted

    # --- Value Range Static Method ---

    def test_value_range_single_digit(self):
        """Test value_range for single digit (excludes 0)."""
        min_val, max_val = OperandShape.value_range(1)
        assert min_val == 1
        assert max_val == 9

    def test_value_range_two_digits(self):
        """Test value_range for 2 digits."""
        min_val, max_val = OperandShape.value_range(2)
        assert min_val == 10
        assert max_val == 99

    def test_value_range_three_digits(self):
        """Test value_range for 3 digits."""
        min_val, max_val = OperandShape.value_range(3)
        assert min_val == 100
        assert max_val == 999

    def test_value_range_four_digits(self):
        """Test value_range for 4 digits."""
        min_val, max_val = OperandShape.value_range(4)
        assert min_val == 1000
        assert max_val == 9999

    def test_value_range_ten_digits(self):
        """Test value_range for 10 digits (maximum)."""
        min_val, max_val = OperandShape.value_range(10)
        assert min_val == 10**9
        assert max_val == 10**10 - 1

    def test_value_range_formula(self):
        """Test value_range follows correct formula for various digit counts."""
        for digits in range(2, 11):
            min_val, max_val = OperandShape.value_range(digits)
            assert min_val == 10 ** (digits - 1)
            assert max_val == 10**digits - 1

    def test_value_range_zero_raises(self):
        """Test value_range raises for 0 digits."""
        with pytest.raises(ValueError, match="digit_count must be 1-10, got 0"):
            OperandShape.value_range(0)

    def test_value_range_negative_raises(self):
        """Test value_range raises for negative digits."""
        with pytest.raises(ValueError, match="digit_count must be 1-10, got -1"):
            OperandShape.value_range(-1)

    def test_value_range_too_large_raises(self):
        """Test value_range raises for > 10 digits."""
        with pytest.raises(ValueError, match="digit_count must be 1-10, got 11"):
            OperandShape.value_range(11)

    def test_value_range_type_error(self):
        """Test value_range raises TypeError for non-int."""
        with pytest.raises(TypeError, match="digit_count must be int, got str"):
            OperandShape.value_range("3")  # type: ignore
        with pytest.raises(TypeError, match="digit_count must be int, got float"):
            OperandShape.value_range(3.0)  # type: ignore

    # --- Frozen Immutability ---

    def test_frozen_immutable(self):
        """Test that OperandShape is immutable (frozen dataclass)."""
        shape = OperandShape(4, 3)
        with pytest.raises(AttributeError):
            shape.a_digits = 5  # type: ignore

    # --- Equality and Hashing ---

    def test_equality(self):
        """Test equality comparison."""
        shape1 = OperandShape(4, 3)
        shape2 = OperandShape(4, 3)
        shape3 = OperandShape(3, 4)
        assert shape1 == shape2
        assert shape1 != shape3

    def test_hashable(self):
        """Test that OperandShape is hashable and usable in sets."""
        shape1 = OperandShape(4, 3)
        shape2 = OperandShape(4, 3)
        shape3 = OperandShape(3, 4)
        shape_set = {shape1, shape2, shape3}
        assert len(shape_set) == 2
        assert shape1 in shape_set


class TestShapeMatrix:
    """Tests for ShapeMatrix dataclass."""

    # --- Basic Construction ---

    def test_valid_construction(self):
        """Test valid ShapeMatrix construction."""
        shapes = (OperandShape(4, 4), OperandShape(4, 3))
        matrix = ShapeMatrix(shapes=shapes, is_commutative=True)
        assert matrix.shapes == shapes
        assert matrix.is_commutative is True

    def test_single_shape(self):
        """Test ShapeMatrix with single shape."""
        shapes = (OperandShape(2, 2),)
        matrix = ShapeMatrix(shapes=shapes)
        assert len(matrix.shapes) == 1
        assert matrix.is_commutative is True  # default

    def test_default_commutative(self):
        """Test is_commutative defaults to True."""
        matrix = ShapeMatrix(shapes=(OperandShape(4, 3),))
        assert matrix.is_commutative is True

    def test_non_commutative(self):
        """Test explicit non-commutative construction."""
        matrix = ShapeMatrix(
            shapes=(OperandShape(4, 3), OperandShape(4, 2)), is_commutative=False
        )
        assert matrix.is_commutative is False

    # --- Validation Errors ---

    def test_empty_shapes_raises(self):
        """Test that empty shapes tuple raises ValueError."""
        with pytest.raises(ValueError, match="At least one shape required"):
            ShapeMatrix(shapes=())

    def test_shapes_not_tuple_raises(self):
        """Test that non-tuple shapes raises TypeError."""
        with pytest.raises(TypeError, match="shapes must be tuple, got list"):
            ShapeMatrix(shapes=[OperandShape(4, 3)])  # type: ignore

    def test_is_commutative_type_error(self):
        """Test that non-bool is_commutative raises TypeError."""
        with pytest.raises(TypeError, match="is_commutative must be bool, got str"):
            ShapeMatrix(shapes=(OperandShape(4, 3),), is_commutative="True")  # type: ignore

    # --- get_all_variants Method ---

    def test_get_all_variants_commutative_single(self):
        """Test get_all_variants for commutative with single shape."""
        matrix = ShapeMatrix(shapes=(OperandShape(4, 3),), is_commutative=True)
        variants = matrix.get_all_variants()
        assert len(variants) == 2
        # Original
        assert variants[0] == (OperandShape(4, 3), False)
        # Commuted (same shape, flag set to True - generator handles swapping)
        assert variants[1] == (OperandShape(4, 3), True)

    def test_get_all_variants_commutative_multiple(self):
        """Test get_all_variants for commutative with multiple shapes."""
        matrix = ShapeMatrix(
            shapes=(OperandShape(4, 4), OperandShape(4, 3), OperandShape(4, 2)),
            is_commutative=True,
        )
        variants = matrix.get_all_variants()
        assert len(variants) == 6
        # Check shape keys and commuted flags
        # Note: Shape keys stay the same; is_commuted flag indicates if generator should swap
        expected = [
            ("4x4", False),
            ("4x4", True),  # Symmetric, but still generated
            ("4x3", False),
            ("4x3", True),  # Same shape, flag set
            ("4x2", False),
            ("4x2", True),  # Same shape, flag set
        ]
        actual = [(v[0].key, v[1]) for v in variants]
        assert actual == expected

    def test_get_all_variants_non_commutative(self):
        """Test get_all_variants for non-commutative (no duplicates)."""
        matrix = ShapeMatrix(
            shapes=(OperandShape(4, 4), OperandShape(4, 3)), is_commutative=False
        )
        variants = matrix.get_all_variants()
        assert len(variants) == 2
        # Only original ordering
        assert variants[0] == (OperandShape(4, 4), False)
        assert variants[1] == (OperandShape(4, 3), False)

    def test_get_all_variants_order_preserved(self):
        """Test that variant order matches shape order."""
        shapes = (OperandShape(3, 2), OperandShape(2, 1), OperandShape(4, 3))
        matrix = ShapeMatrix(shapes=shapes, is_commutative=True)
        variants = matrix.get_all_variants()
        # Each shape should produce original then commuted
        # Shape keys stay the same; is_commuted flag alternates
        assert variants[0][0].key == "3x2"
        assert variants[0][1] == False
        assert variants[1][0].key == "3x2"
        assert variants[1][1] == True
        assert variants[2][0].key == "2x1"
        assert variants[2][1] == False
        assert variants[3][0].key == "2x1"
        assert variants[3][1] == True
        assert variants[4][0].key == "4x3"
        assert variants[4][1] == False
        assert variants[5][0].key == "4x3"
        assert variants[5][1] == True

    # --- total_variants Property ---

    def test_total_variants_commutative(self):
        """Test total_variants for commutative operations."""
        matrix = ShapeMatrix(
            shapes=(OperandShape(4, 4), OperandShape(4, 3), OperandShape(4, 2)),
            is_commutative=True,
        )
        assert matrix.total_variants == 6  # 3 shapes * 2

    def test_total_variants_non_commutative(self):
        """Test total_variants for non-commutative operations."""
        matrix = ShapeMatrix(
            shapes=(OperandShape(4, 4), OperandShape(4, 3), OperandShape(4, 2)),
            is_commutative=False,
        )
        assert matrix.total_variants == 3  # 3 shapes * 1

    def test_total_variants_single_commutative(self):
        """Test total_variants for single shape commutative."""
        matrix = ShapeMatrix(shapes=(OperandShape(2, 2),), is_commutative=True)
        assert matrix.total_variants == 2

    def test_total_variants_single_non_commutative(self):
        """Test total_variants for single shape non-commutative."""
        matrix = ShapeMatrix(shapes=(OperandShape(2, 2),), is_commutative=False)
        assert matrix.total_variants == 1

    def test_total_variants_matches_get_all_variants_length(self):
        """Test that total_variants matches actual len(get_all_variants())."""
        for is_comm in [True, False]:
            for num_shapes in [1, 3, 5]:
                shapes = tuple(OperandShape(i + 1, i) for i in range(1, num_shapes + 1))
                matrix = ShapeMatrix(shapes=shapes, is_commutative=is_comm)
                assert matrix.total_variants == len(matrix.get_all_variants())

    # --- Frozen Immutability ---

    def test_frozen_immutable(self):
        """Test that ShapeMatrix is immutable."""
        matrix = ShapeMatrix(shapes=(OperandShape(4, 3),))
        with pytest.raises(AttributeError):
            matrix.is_commutative = False  # type: ignore


class TestDifficultyTier:
    """Tests for DifficultyTier dataclass."""

    # --- Basic Construction ---

    def test_valid_construction(self):
        """Test valid DifficultyTier construction."""
        tier = DifficultyTier(threshold=0.5, params={"carry_prob": 0.3})
        assert tier.threshold == 0.5
        assert tier.params == {"carry_prob": 0.3}

    def test_threshold_1_0(self):
        """Test threshold at maximum (1.0)."""
        tier = DifficultyTier(threshold=1.0, params={"key": "value"})
        assert tier.threshold == 1.0

    def test_threshold_near_zero(self):
        """Test threshold just above 0."""
        tier = DifficultyTier(threshold=0.01, params={})
        assert tier.threshold == 0.01

    def test_empty_params(self):
        """Test empty params dictionary."""
        tier = DifficultyTier(threshold=0.5, params={})
        assert tier.params == {}

    def test_complex_params(self):
        """Test complex params dictionary."""
        params = {
            "carry_prob": 0.7,
            "max_value": 1000,
            "strategy": "aggressive",
            "nested": {"a": 1, "b": 2},
        }
        tier = DifficultyTier(threshold=0.8, params=params)
        assert tier.params == params

    def test_int_threshold_accepted(self):
        """Test that integer threshold (1) is accepted."""
        tier = DifficultyTier(threshold=1, params={})
        assert tier.threshold == 1

    # --- Validation Errors ---

    def test_threshold_zero_raises(self):
        """Test that threshold=0.0 raises ValueError."""
        with pytest.raises(ValueError, match=r"threshold must be in \(0\.0, 1\.0\], got 0\.0"):
            DifficultyTier(threshold=0.0, params={})

    def test_threshold_negative_raises(self):
        """Test that negative threshold raises ValueError."""
        with pytest.raises(ValueError, match=r"threshold must be in \(0\.0, 1\.0\], got -0\.5"):
            DifficultyTier(threshold=-0.5, params={})

    def test_threshold_greater_than_one_raises(self):
        """Test that threshold > 1.0 raises ValueError."""
        with pytest.raises(ValueError, match=r"threshold must be in \(0\.0, 1\.0\], got 1\.5"):
            DifficultyTier(threshold=1.5, params={})

    def test_threshold_type_error(self):
        """Test that non-numeric threshold raises TypeError."""
        with pytest.raises(TypeError, match="threshold must be float or int, got str"):
            DifficultyTier(threshold="0.5", params={})  # type: ignore

    def test_params_type_error(self):
        """Test that non-dict params raises TypeError."""
        with pytest.raises(TypeError, match="params must be dict, got list"):
            DifficultyTier(threshold=0.5, params=[])  # type: ignore

    # --- Frozen Immutability ---

    def test_frozen_immutable(self):
        """Test that DifficultyTier is immutable."""
        tier = DifficultyTier(threshold=0.5, params={"key": "value"})
        with pytest.raises(AttributeError):
            tier.threshold = 0.6  # type: ignore


class TestStageConfig:
    """Tests for StageConfig dataclass."""

    @pytest.fixture
    def valid_shape_matrix(self):
        """Create a valid ShapeMatrix for testing."""
        return ShapeMatrix(
            shapes=(OperandShape(4, 4), OperandShape(4, 3)),
            is_commutative=True,
        )

    @pytest.fixture
    def valid_difficulty_tiers(self):
        """Create valid difficulty tiers for testing."""
        return (
            DifficultyTier(0.5, {"carry_prob": 0.3}),
            DifficultyTier(1.0, {"carry_prob": 0.7}),
        )

    @pytest.fixture
    def valid_config(self, valid_shape_matrix, valid_difficulty_tiers):
        """Create a valid StageConfig for testing."""
        return StageConfig(
            stage_id="2h",
            domain=Domain.ARITHMETIC,
            operation="addition",
            shape_matrix=valid_shape_matrix,
            difficulty_tiers=valid_difficulty_tiers,
            reasoning_strategy="carry_pattern",
            problem_type="addition_4_digit",
        )

    # --- Basic Construction ---

    def test_valid_construction(self, valid_config):
        """Test valid StageConfig construction."""
        assert valid_config.stage_id == "2h"
        assert valid_config.domain == Domain.ARITHMETIC
        assert valid_config.operation == "addition"
        assert valid_config.reasoning_strategy == "carry_pattern"
        assert valid_config.problem_type == "addition_4_digit"

    def test_single_difficulty_tier(self, valid_shape_matrix):
        """Test StageConfig with single difficulty tier."""
        config = StageConfig(
            stage_id="1a",
            domain=Domain.ARITHMETIC,
            operation="addition",
            shape_matrix=valid_shape_matrix,
            difficulty_tiers=(DifficultyTier(1.0, {}),),
            reasoning_strategy="simple",
            problem_type="addition_simple",
        )
        assert len(config.difficulty_tiers) == 1

    def test_multiple_difficulty_tiers(self, valid_shape_matrix):
        """Test StageConfig with multiple difficulty tiers."""
        tiers = (
            DifficultyTier(0.25, {"level": "easy"}),
            DifficultyTier(0.5, {"level": "medium"}),
            DifficultyTier(0.75, {"level": "hard"}),
            DifficultyTier(1.0, {"level": "extreme"}),
        )
        config = StageConfig(
            stage_id="2j",
            domain=Domain.ARITHMETIC,
            operation="multiplication",
            shape_matrix=valid_shape_matrix,
            difficulty_tiers=tiers,
            reasoning_strategy="distributive",
            problem_type="multiplication_large",
        )
        assert len(config.difficulty_tiers) == 4

    # --- Validation Errors ---

    def test_empty_stage_id_raises(self, valid_shape_matrix, valid_difficulty_tiers):
        """Test that empty stage_id raises ValueError."""
        with pytest.raises(ValueError, match="stage_id cannot be empty"):
            StageConfig(
                stage_id="",
                domain=Domain.ARITHMETIC,
                operation="addition",
                shape_matrix=valid_shape_matrix,
                difficulty_tiers=valid_difficulty_tiers,
                reasoning_strategy="carry",
                problem_type="addition_test",
            )

    def test_whitespace_stage_id_raises(self, valid_shape_matrix, valid_difficulty_tiers):
        """Test that whitespace-only stage_id raises ValueError."""
        with pytest.raises(ValueError, match="stage_id cannot be empty"):
            StageConfig(
                stage_id="   ",
                domain=Domain.ARITHMETIC,
                operation="addition",
                shape_matrix=valid_shape_matrix,
                difficulty_tiers=valid_difficulty_tiers,
                reasoning_strategy="carry",
                problem_type="addition_test",
            )

    def test_empty_operation_raises(self, valid_shape_matrix, valid_difficulty_tiers):
        """Test that empty operation raises ValueError."""
        with pytest.raises(ValueError, match="operation cannot be empty"):
            StageConfig(
                stage_id="2a",
                domain=Domain.ARITHMETIC,
                operation="",
                shape_matrix=valid_shape_matrix,
                difficulty_tiers=valid_difficulty_tiers,
                reasoning_strategy="carry",
                problem_type="addition_test",
            )

    def test_empty_reasoning_strategy_raises(self, valid_shape_matrix, valid_difficulty_tiers):
        """Test that empty reasoning_strategy raises ValueError."""
        with pytest.raises(ValueError, match="reasoning_strategy cannot be empty"):
            StageConfig(
                stage_id="2a",
                domain=Domain.ARITHMETIC,
                operation="addition",
                shape_matrix=valid_shape_matrix,
                difficulty_tiers=valid_difficulty_tiers,
                reasoning_strategy="",
                problem_type="addition_test",
            )

    def test_empty_problem_type_raises(self, valid_shape_matrix, valid_difficulty_tiers):
        """Test that empty problem_type raises ValueError."""
        with pytest.raises(ValueError, match="problem_type cannot be empty"):
            StageConfig(
                stage_id="2a",
                domain=Domain.ARITHMETIC,
                operation="addition",
                shape_matrix=valid_shape_matrix,
                difficulty_tiers=valid_difficulty_tiers,
                reasoning_strategy="carry",
                problem_type="",
            )

    def test_empty_difficulty_tiers_raises(self, valid_shape_matrix):
        """Test that empty difficulty_tiers raises ValueError."""
        with pytest.raises(ValueError, match="At least one difficulty tier required"):
            StageConfig(
                stage_id="2a",
                domain=Domain.ARITHMETIC,
                operation="addition",
                shape_matrix=valid_shape_matrix,
                difficulty_tiers=(),
                reasoning_strategy="carry",
                problem_type="addition_test",
            )

    def test_unordered_difficulty_tiers_raises(self, valid_shape_matrix):
        """Test that unordered difficulty tiers raises ValueError."""
        # Thresholds not in ascending order
        bad_tiers = (
            DifficultyTier(0.7, {}),
            DifficultyTier(0.3, {}),  # Should come first
            DifficultyTier(1.0, {}),
        )
        with pytest.raises(ValueError, match="Difficulty tiers must be ordered by threshold"):
            StageConfig(
                stage_id="2a",
                domain=Domain.ARITHMETIC,
                operation="addition",
                shape_matrix=valid_shape_matrix,
                difficulty_tiers=bad_tiers,
                reasoning_strategy="carry",
                problem_type="addition_test",
            )

    def test_stage_id_type_error(self, valid_shape_matrix, valid_difficulty_tiers):
        """Test that non-str stage_id raises TypeError."""
        with pytest.raises(TypeError, match="stage_id must be str, got int"):
            StageConfig(
                stage_id=42,  # type: ignore
                domain=Domain.ARITHMETIC,
                operation="addition",
                shape_matrix=valid_shape_matrix,
                difficulty_tiers=valid_difficulty_tiers,
                reasoning_strategy="carry",
                problem_type="addition_test",
            )

    def test_domain_type_error(self, valid_shape_matrix, valid_difficulty_tiers):
        """Test that non-Domain domain raises TypeError."""
        with pytest.raises(TypeError, match="domain must be Domain enum"):
            StageConfig(
                stage_id="2a",
                domain="arithmetic",  # type: ignore
                operation="addition",
                shape_matrix=valid_shape_matrix,
                difficulty_tiers=valid_difficulty_tiers,
                reasoning_strategy="carry",
                problem_type="addition_test",
            )

    def test_shape_matrix_type_error(self, valid_difficulty_tiers):
        """Test that non-ShapeMatrix shape_matrix raises TypeError."""
        with pytest.raises(TypeError, match="shape_matrix must be ShapeMatrix"):
            StageConfig(
                stage_id="2a",
                domain=Domain.ARITHMETIC,
                operation="addition",
                shape_matrix=(OperandShape(4, 3),),  # type: ignore
                difficulty_tiers=valid_difficulty_tiers,
                reasoning_strategy="carry",
                problem_type="addition_test",
            )

    def test_difficulty_tiers_type_error(self, valid_shape_matrix):
        """Test that non-tuple difficulty_tiers raises TypeError."""
        with pytest.raises(TypeError, match="difficulty_tiers must be tuple"):
            StageConfig(
                stage_id="2a",
                domain=Domain.ARITHMETIC,
                operation="addition",
                shape_matrix=valid_shape_matrix,
                difficulty_tiers=[DifficultyTier(1.0, {})],  # type: ignore
                reasoning_strategy="carry",
                problem_type="addition_test",
            )

    # --- get_shape_variants Method ---

    def test_get_shape_variants(self, valid_config):
        """Test get_shape_variants returns correct variants."""
        variants = valid_config.get_shape_variants()
        # 2 shapes * 2 (commutative) = 4 variants
        assert len(variants) == 4
        # Shape keys stay the same; is_commuted flag alternates
        expected_keys = ["4x4", "4x4", "4x3", "4x3"]
        actual_keys = [v[0].key for v in variants]
        assert actual_keys == expected_keys

    def test_get_shape_variants_non_commutative(self, valid_difficulty_tiers):
        """Test get_shape_variants for non-commutative operation."""
        matrix = ShapeMatrix(
            shapes=(OperandShape(4, 4), OperandShape(4, 3)),
            is_commutative=False,
        )
        config = StageConfig(
            stage_id="2b",
            domain=Domain.ARITHMETIC,
            operation="subtraction",
            shape_matrix=matrix,
            difficulty_tiers=valid_difficulty_tiers,
            reasoning_strategy="borrow",
            problem_type="subtraction_test",
        )
        variants = config.get_shape_variants()
        assert len(variants) == 2
        # Only original orderings
        assert all(not v[1] for v in variants)  # None are commuted

    # --- get_params_for_difficulty Method ---

    def test_get_params_for_difficulty_first_tier(self, valid_config):
        """Test get_params_for_difficulty returns first tier params."""
        params = valid_config.get_params_for_difficulty(0.3)
        assert params == {"carry_prob": 0.3}

    def test_get_params_for_difficulty_second_tier(self, valid_config):
        """Test get_params_for_difficulty returns second tier params."""
        params = valid_config.get_params_for_difficulty(0.7)
        assert params == {"carry_prob": 0.7}

    def test_get_params_for_difficulty_at_threshold(self, valid_config):
        """Test get_params_for_difficulty at exact threshold."""
        # At 0.5 threshold, should use first tier
        params = valid_config.get_params_for_difficulty(0.5)
        assert params == {"carry_prob": 0.3}

    def test_get_params_for_difficulty_at_max(self, valid_config):
        """Test get_params_for_difficulty at maximum (1.0)."""
        params = valid_config.get_params_for_difficulty(1.0)
        assert params == {"carry_prob": 0.7}

    def test_get_params_for_difficulty_at_zero(self, valid_config):
        """Test get_params_for_difficulty at minimum (0.0)."""
        params = valid_config.get_params_for_difficulty(0.0)
        assert params == {"carry_prob": 0.3}

    def test_get_params_for_difficulty_multi_tier(self, valid_shape_matrix):
        """Test get_params_for_difficulty with multiple tiers."""
        tiers = (
            DifficultyTier(0.25, {"level": 1}),
            DifficultyTier(0.5, {"level": 2}),
            DifficultyTier(0.75, {"level": 3}),
            DifficultyTier(1.0, {"level": 4}),
        )
        config = StageConfig(
            stage_id="2j",
            domain=Domain.ARITHMETIC,
            operation="multiplication",
            shape_matrix=valid_shape_matrix,
            difficulty_tiers=tiers,
            reasoning_strategy="distributive",
            problem_type="multiplication_test",
        )
        assert config.get_params_for_difficulty(0.1)["level"] == 1
        assert config.get_params_for_difficulty(0.25)["level"] == 1
        assert config.get_params_for_difficulty(0.26)["level"] == 2
        assert config.get_params_for_difficulty(0.5)["level"] == 2
        assert config.get_params_for_difficulty(0.51)["level"] == 3
        assert config.get_params_for_difficulty(0.75)["level"] == 3
        assert config.get_params_for_difficulty(0.76)["level"] == 4
        assert config.get_params_for_difficulty(1.0)["level"] == 4

    def test_get_params_for_difficulty_invalid_range(self, valid_config):
        """Test get_params_for_difficulty with out-of-range difficulty."""
        with pytest.raises(ValueError, match=r"difficulty must be in \[0\.0, 1\.0\]"):
            valid_config.get_params_for_difficulty(-0.1)
        with pytest.raises(ValueError, match=r"difficulty must be in \[0\.0, 1\.0\]"):
            valid_config.get_params_for_difficulty(1.5)

    def test_get_params_for_difficulty_type_error(self, valid_config):
        """Test get_params_for_difficulty with invalid type."""
        with pytest.raises(TypeError, match="difficulty must be float or int"):
            valid_config.get_params_for_difficulty("0.5")  # type: ignore

    def test_get_params_for_difficulty_int_accepted(self, valid_config):
        """Test that integer difficulty values are accepted."""
        params = valid_config.get_params_for_difficulty(0)  # int
        assert params == {"carry_prob": 0.3}
        params = valid_config.get_params_for_difficulty(1)  # int
        assert params == {"carry_prob": 0.7}

    # --- Frozen Immutability ---

    def test_frozen_immutable(self, valid_config):
        """Test that StageConfig is immutable."""
        with pytest.raises(AttributeError):
            valid_config.stage_id = "new_id"  # type: ignore


class TestThresholdOrdering:
    """Integration tests for difficulty tier threshold ordering."""

    def test_properly_ordered_thresholds(self):
        """Test that properly ordered thresholds are accepted."""
        matrix = ShapeMatrix(shapes=(OperandShape(2, 2),))
        tiers = (
            DifficultyTier(0.1, {}),
            DifficultyTier(0.2, {}),
            DifficultyTier(0.3, {}),
            DifficultyTier(0.5, {}),
            DifficultyTier(1.0, {}),
        )
        config = StageConfig(
            stage_id="test",
            domain=Domain.ARITHMETIC,
            operation="test",
            shape_matrix=matrix,
            difficulty_tiers=tiers,
            reasoning_strategy="test",
            problem_type="test",
        )
        assert len(config.difficulty_tiers) == 5

    def test_duplicate_thresholds_allowed(self):
        """Test that duplicate thresholds are NOT rejected (edge case)."""
        # This tests the actual behavior - duplicate thresholds are technically
        # "ordered" since [0.5, 0.5] == sorted([0.5, 0.5])
        matrix = ShapeMatrix(shapes=(OperandShape(2, 2),))
        tiers = (
            DifficultyTier(0.5, {"tier": "first"}),
            DifficultyTier(0.5, {"tier": "second"}),  # Same threshold
            DifficultyTier(1.0, {"tier": "last"}),
        )
        # This should work because thresholds == sorted(thresholds)
        config = StageConfig(
            stage_id="test",
            domain=Domain.ARITHMETIC,
            operation="test",
            shape_matrix=matrix,
            difficulty_tiers=tiers,
            reasoning_strategy="test",
            problem_type="test",
        )
        # First matching tier should be used
        assert config.get_params_for_difficulty(0.5)["tier"] == "first"
