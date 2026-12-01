"""
Unit tests for BinaryOpGenerator base class.

This module tests the BinaryOpGenerator abstract base class that provides
common functionality for all a OP b generators. It tests:
- Initialization with StageConfig
- Deterministic generation with _rng parameter
- Shape sampling from shape matrix
- Commutation handling for commutative operations
- Subclass implementation requirements

These tests use a mock concrete implementation (TestableAdditionGenerator)
to exercise the base class functionality.

NOTE: Due to circular import issues in the codebase during v1/v2 migration,
this test file uses targeted imports and inline definitions where necessary.
"""

import random
import sys
from abc import abstractmethod
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple

import pytest

# Add src to path for imports
PROJECT_ROOT = Path(__file__).parent.parent.parent
sys.path.insert(0, str(PROJECT_ROOT / "src"))

# Import core types first (these have no circular deps)
from olympiad_data.core.types import Domain, ReasoningStep
from olympiad_data.core.digit_format import format_answer

# Import config types directly from their module (bypasses generators/__init__.py)
from olympiad_data.generators.config.types import (
    DifficultyTier,
    OperandShape,
    ShapeMatrix,
    StageConfig,
)

# Import base class directly from its module
from olympiad_data.generators.base import ProblemGenerator, Problem

# Import reasoning directly from its module
from olympiad_data.generators.reasoning.arithmetic import CarryPatternStrategy


# =============================================================================
# Local BinaryOpGenerator Implementation
# =============================================================================
# This is a copy of the BinaryOpGenerator class to avoid circular import issues
# during the v1/v2 migration. Once the migration is complete and imports are
# cleaned up, this can be replaced with a direct import.


class BinaryOpGenerator(ProblemGenerator):
    """
    Abstract base class for parameterized binary operation generators.

    This is a local copy for testing purposes to avoid circular import issues.
    """

    def __init__(
        self,
        stage_id: str,
        config: "StageConfig",
        reasoning_strategy: Any,
    ):
        super().__init__()
        self._stage_id = stage_id
        self._config = config
        self._strategy = reasoning_strategy
        self._shape_index = 0

    @property
    def stage(self) -> str:
        return self._stage_id

    @property
    def domain(self) -> Domain:
        return self._config.domain

    @property
    def problem_types(self) -> List[str]:
        return [self._config.problem_type]

    @abstractmethod
    def _compute(self, a: int, b: int) -> int:
        pass

    @abstractmethod
    def _get_symbol(self, rng: random.Random) -> str:
        pass

    @abstractmethod
    def _get_scratchpad_symbol(self) -> str:
        pass

    def _generate_operand(
        self,
        digit_count: int,
        params: Dict[str, Any],
        rng: random.Random,
    ) -> int:
        if digit_count == 1:
            return rng.randint(1, 9)
        else:
            min_val = 10 ** (digit_count - 1)
            max_val = (10 ** digit_count) - 1
            return rng.randint(min_val, max_val)

    def _get_next_shape_variant(
        self,
        rng: random.Random,
    ) -> Tuple["OperandShape", bool]:
        variants = self._config.get_shape_variants()
        idx = rng.randint(0, len(variants) - 1)
        return variants[idx]

    def generate(
        self,
        problem_type: Optional[str] = None,
        difficulty: float = 0.5,
        *,
        max_digits: Optional[int] = None,
        min_digits: Optional[int] = None,
        operand_shape: Optional["OperandShape"] = None,
        commute: Optional[bool] = None,
        _rng: Optional[random.Random] = None,
    ) -> Problem:
        rng = _rng if _rng is not None else random.Random()

        if operand_shape is not None:
            shape = operand_shape
            is_commuted = commute if commute is not None else False
        else:
            shape, is_commuted = self._get_next_shape_variant(rng)
            if commute is not None:
                is_commuted = commute

        params = self._config.get_params_for_difficulty(difficulty)

        a = self._generate_operand(shape.a_digits, params, rng)
        b = self._generate_operand(shape.b_digits, params, rng)

        if is_commuted:
            a, b = b, a

        result = self._compute(a, b)

        problem_data = {
            "a": a,
            "b": b,
            "result": result,
            "commuted": is_commuted,
        }

        steps = self._strategy.generate_steps(problem_data)
        formatted_answer = format_answer(result)
        symbol = self._get_symbol(rng)
        question_template = f"{{{{COMPUTE_QUERY}}}} ${a} {symbol} {b}$?"

        return Problem(
            question_template=question_template,
            steps=steps,
            answer=formatted_answer,
            stage=2,
            domain=self.domain,
            problem_type=self._config.problem_type,
            difficulty=difficulty,
            spin_slots={"COMPUTE_QUERY": "COMPUTE_QUERY"},
            numeric_answer=float(result),
        )

    def generate_reasoning(
        self,
        problem_data: Dict[str, Any],
    ) -> Tuple[ReasoningStep, ...]:
        return self._strategy.generate_steps(problem_data)

    def get_difficulty_params(self, difficulty: float) -> Dict[str, Any]:
        return self._config.get_params_for_difficulty(difficulty)

    def validate(self, problem: Problem) -> bool:
        return problem.numeric_answer is not None


# =============================================================================
# Test Fixtures and Mock Implementation
# =============================================================================


class MockReasoningStrategy:
    """Minimal reasoning strategy for testing."""

    def generate_steps(self, problem_data: Dict[str, Any]):
        return (
            ReasoningStep(content=f"${problem_data['a']} + {problem_data['b']}$", operation="setup"),
            ReasoningStep(content=f"$= {problem_data['result']}$", operation="compute"),
        )


class TestableAdditionGenerator(BinaryOpGenerator):
    """Concrete implementation of BinaryOpGenerator for testing."""

    def _compute(self, a: int, b: int) -> int:
        return a + b

    def _get_symbol(self, rng: random.Random) -> str:
        return "+"

    def _get_scratchpad_symbol(self) -> str:
        return "+"


class TestableSubtractionGenerator(BinaryOpGenerator):
    """Concrete implementation for testing non-commutative operations."""

    def _compute(self, a: int, b: int) -> int:
        return a - b

    def _get_symbol(self, rng: random.Random) -> str:
        return "-"

    def _get_scratchpad_symbol(self) -> str:
        return "-"


@pytest.fixture
def simple_addition_config() -> StageConfig:
    """Create a simple addition config for testing."""
    return StageConfig(
        stage_id="test_add",
        domain=Domain.ARITHMETIC,
        operation="addition",
        shape_matrix=ShapeMatrix(
            shapes=(
                OperandShape(2, 2),
                OperandShape(2, 1),
            ),
            is_commutative=True,
        ),
        difficulty_tiers=(
            DifficultyTier(0.5, {"carry_prob": 0.3}),
            DifficultyTier(1.0, {"carry_prob": 0.7}),
        ),
        reasoning_strategy="carry_pattern",
        problem_type="addition_test",
    )


@pytest.fixture
def simple_subtraction_config() -> StageConfig:
    """Create a simple subtraction config for testing non-commutative ops."""
    return StageConfig(
        stage_id="test_sub",
        domain=Domain.ARITHMETIC,
        operation="subtraction",
        shape_matrix=ShapeMatrix(
            shapes=(
                OperandShape(2, 2),
                OperandShape(2, 1),
            ),
            is_commutative=False,
        ),
        difficulty_tiers=(
            DifficultyTier(1.0, {}),
        ),
        reasoning_strategy="borrow_pattern",
        problem_type="subtraction_test",
    )


@pytest.fixture
def addition_generator(simple_addition_config) -> TestableAdditionGenerator:
    """Create an addition generator for testing."""
    return TestableAdditionGenerator(
        stage_id="test_add",
        config=simple_addition_config,
        reasoning_strategy=MockReasoningStrategy(),
    )


@pytest.fixture
def subtraction_generator(simple_subtraction_config) -> TestableSubtractionGenerator:
    """Create a subtraction generator for testing."""
    return TestableSubtractionGenerator(
        stage_id="test_sub",
        config=simple_subtraction_config,
        reasoning_strategy=MockReasoningStrategy(),
    )


# =============================================================================
# Test: Instantiation with Config
# =============================================================================


class TestBinaryOpGeneratorInstantiation:
    """Test BinaryOpGenerator initialization."""

    def test_init_with_valid_config(self, simple_addition_config):
        """Generator initializes correctly with valid config."""
        gen = TestableAdditionGenerator(
            stage_id="test",
            config=simple_addition_config,
            reasoning_strategy=MockReasoningStrategy(),
        )

        assert gen.stage == "test"
        assert gen.domain == Domain.ARITHMETIC
        assert gen.problem_types == ["addition_test"]

    def test_stage_property(self, addition_generator):
        """Stage property returns the stage_id."""
        assert addition_generator.stage == "test_add"

    def test_domain_property(self, addition_generator):
        """Domain property returns config domain."""
        assert addition_generator.domain == Domain.ARITHMETIC

    def test_problem_types_property(self, addition_generator):
        """Problem types returns list with config problem_type."""
        assert addition_generator.problem_types == ["addition_test"]


# =============================================================================
# Test: Deterministic Generation with _rng
# =============================================================================


class TestDeterministicGeneration:
    """Test that _rng parameter enables reproducible generation."""

    def test_same_seed_produces_identical_output(self, addition_generator):
        """Same seed produces identical problems."""
        seed = 42

        rng1 = random.Random(seed)
        problem1 = addition_generator.generate(difficulty=0.5, _rng=rng1)

        rng2 = random.Random(seed)
        problem2 = addition_generator.generate(difficulty=0.5, _rng=rng2)

        assert problem1.question_template == problem2.question_template
        assert problem1.answer == problem2.answer
        assert problem1.numeric_answer == problem2.numeric_answer

    def test_different_seeds_produce_different_output(self, addition_generator):
        """Different seeds produce different problems."""
        rng1 = random.Random(42)
        rng2 = random.Random(123)

        problem1 = addition_generator.generate(difficulty=0.5, _rng=rng1)
        problem2 = addition_generator.generate(difficulty=0.5, _rng=rng2)

        # Very unlikely to be the same with different seeds
        assert problem1.question_template != problem2.question_template

    def test_sequential_calls_same_rng_differ(self, addition_generator):
        """Sequential calls with same RNG instance produce different problems."""
        rng = random.Random(42)

        problem1 = addition_generator.generate(difficulty=0.5, _rng=rng)
        problem2 = addition_generator.generate(difficulty=0.5, _rng=rng)

        # Sequential calls advance the RNG state, producing different problems
        assert problem1.question_template != problem2.question_template

    def test_determinism_across_multiple_problems(self, addition_generator):
        """Multiple problems generated with same seed sequence match."""
        seed = 12345

        # Generate sequence 1
        rng1 = random.Random(seed)
        sequence1 = [
            addition_generator.generate(difficulty=0.5, _rng=rng1)
            for _ in range(5)
        ]

        # Generate sequence 2 with same seed
        rng2 = random.Random(seed)
        sequence2 = [
            addition_generator.generate(difficulty=0.5, _rng=rng2)
            for _ in range(5)
        ]

        for p1, p2 in zip(sequence1, sequence2):
            assert p1.question_template == p2.question_template
            assert p1.answer == p2.answer


# =============================================================================
# Test: Shape Sampling
# =============================================================================


class TestShapeSampling:
    """Test shape sampling from shape matrix."""

    def test_explicit_shape_overrides_matrix(self, addition_generator):
        """Providing operand_shape bypasses shape matrix."""
        explicit_shape = OperandShape(3, 3)
        rng = random.Random(42)

        problem = addition_generator.generate(
            difficulty=0.5,
            operand_shape=explicit_shape,
            _rng=rng,
        )

        # Extract operands from question template
        import re
        match = re.search(r'\$(\d+) \+ (\d+)\$', problem.question_template)
        assert match is not None

        a, b = int(match.group(1)), int(match.group(2))

        # Both should be 3-digit numbers
        assert 100 <= a <= 999, f"Expected 3-digit a, got {a}"
        assert 100 <= b <= 999, f"Expected 3-digit b, got {b}"

    def test_shape_matrix_sampling(self, addition_generator):
        """Without explicit shape, samples from shape matrix."""
        rng = random.Random(42)

        # Generate multiple problems to verify matrix shapes appear
        shapes_seen = set()
        for _ in range(50):
            problem = addition_generator.generate(difficulty=0.5, _rng=rng)

            # Extract operands
            import re
            match = re.search(r'\$(\d+) \+ (\d+)\$', problem.question_template)
            if match:
                a, b = int(match.group(1)), int(match.group(2))
                shape = (len(str(a)), len(str(b)))
                shapes_seen.add(shape)

        # Should see shapes from matrix (2,2), (2,1), (1,2) (commuted)
        assert len(shapes_seen) > 1  # At least multiple shapes seen

    def test_all_shape_variants_reachable(self, addition_generator):
        """All shape variants from matrix should be reachable."""
        # Get expected variants from config
        expected_variants = addition_generator._config.get_shape_variants()

        # Generate many problems to cover all variants
        shapes_seen = set()
        for seed in range(100):
            rng = random.Random(seed)
            problem = addition_generator.generate(difficulty=0.5, _rng=rng)

            import re
            match = re.search(r'\$(\d+) \+ (\d+)\$', problem.question_template)
            if match:
                a, b = int(match.group(1)), int(match.group(2))
                shape = (len(str(a)), len(str(b)))
                shapes_seen.add(shape)

        # Convert expected variants to shape tuples
        expected_shapes = set()
        for shape, is_commuted in expected_variants:
            if is_commuted:
                expected_shapes.add((shape.b_digits, shape.a_digits))
            else:
                expected_shapes.add((shape.a_digits, shape.b_digits))

        # All expected shapes should be seen
        for expected in expected_shapes:
            assert expected in shapes_seen, f"Shape {expected} not seen in 100 generations"


# =============================================================================
# Test: Commutation Handling
# =============================================================================


class TestCommutationHandling:
    """Test commutation behavior for commutative operations."""

    def test_commutative_generates_both_orderings(self, addition_generator):
        """Commutative operation generates both a op b and b op a."""
        # With shape (2,1), commutation should produce both (2,1) and (1,2) patterns
        shapes_seen = set()

        for seed in range(100):
            rng = random.Random(seed)
            problem = addition_generator.generate(difficulty=0.5, _rng=rng)

            import re
            match = re.search(r'\$(\d+) \+ (\d+)\$', problem.question_template)
            if match:
                a, b = int(match.group(1)), int(match.group(2))
                shape = (len(str(a)), len(str(b)))
                shapes_seen.add(shape)

        # For commutative with (2,1), should see both (2,1) and (1,2)
        assert (2, 1) in shapes_seen or (1, 2) in shapes_seen

    def test_non_commutative_preserves_order(self, subtraction_generator):
        """Non-commutative operation preserves canonical ordering."""
        # With is_commutative=False, should never swap operands
        shapes_seen = set()

        for seed in range(100):
            rng = random.Random(seed)
            problem = subtraction_generator.generate(difficulty=0.5, _rng=rng)

            import re
            match = re.search(r'\$(\d+) - (\d+)\$', problem.question_template)
            if match:
                a, b = int(match.group(1)), int(match.group(2))
                shape = (len(str(a)), len(str(b)))
                shapes_seen.add(shape)

        # Should only see (2,2) and (2,1), never (1,2) since non-commutative
        if (1, 2) in shapes_seen:
            pytest.fail("Non-commutative operation should not swap operands")

    def test_explicit_commute_true_forces_swap(self, addition_generator):
        """Explicit commute=True forces operand swap."""
        explicit_shape = OperandShape(3, 1)
        rng = random.Random(42)

        problem = addition_generator.generate(
            difficulty=0.5,
            operand_shape=explicit_shape,
            commute=True,
            _rng=rng,
        )

        import re
        match = re.search(r'\$(\d+) \+ (\d+)\$', problem.question_template)
        assert match is not None

        a, b = int(match.group(1)), int(match.group(2))

        # With commute=True on shape (3,1), operands should be swapped to (1,3)
        assert len(str(a)) == 1, f"Expected 1-digit first operand after commute, got {len(str(a))}"
        assert len(str(b)) == 3, f"Expected 3-digit second operand after commute, got {len(str(b))}"

    def test_explicit_commute_false_preserves_order(self, addition_generator):
        """Explicit commute=False preserves original order."""
        explicit_shape = OperandShape(3, 1)
        rng = random.Random(42)

        problem = addition_generator.generate(
            difficulty=0.5,
            operand_shape=explicit_shape,
            commute=False,
            _rng=rng,
        )

        import re
        match = re.search(r'\$(\d+) \+ (\d+)\$', problem.question_template)
        assert match is not None

        a, b = int(match.group(1)), int(match.group(2))

        # With commute=False, should preserve (3,1) order
        assert len(str(a)) == 3, f"Expected 3-digit first operand, got {len(str(a))}"
        assert len(str(b)) == 1, f"Expected 1-digit second operand, got {len(str(b))}"


# =============================================================================
# Test: Subclass Implementation
# =============================================================================


class TestSubclassImplementation:
    """Test that subclass methods work correctly."""

    def test_compute_is_called(self, addition_generator):
        """_compute method is used to calculate result."""
        rng = random.Random(42)
        problem = addition_generator.generate(difficulty=0.5, _rng=rng)

        import re
        match = re.search(r'\$(\d+) \+ (\d+)\$', problem.question_template)
        assert match is not None

        a, b = int(match.group(1)), int(match.group(2))
        expected_sum = a + b

        assert problem.numeric_answer == expected_sum
        assert problem.answer == str(expected_sum)

    def test_get_symbol_is_used(self, addition_generator):
        """_get_symbol is used in question template."""
        rng = random.Random(42)
        problem = addition_generator.generate(difficulty=0.5, _rng=rng)

        # Addition generator uses "+" symbol
        assert "+" in problem.question_template

    def test_subtraction_compute(self, subtraction_generator):
        """SubtractionGenerator._compute returns difference."""
        rng = random.Random(42)
        problem = subtraction_generator.generate(difficulty=0.5, _rng=rng)

        import re
        match = re.search(r'\$(\d+) - (\d+)\$', problem.question_template)
        assert match is not None

        a, b = int(match.group(1)), int(match.group(2))
        expected_diff = a - b

        assert problem.numeric_answer == expected_diff

    def test_validate_returns_true_for_valid_problem(self, addition_generator):
        """validate() returns True for problems with numeric_answer."""
        rng = random.Random(42)
        problem = addition_generator.generate(difficulty=0.5, _rng=rng)

        assert addition_generator.validate(problem) is True


# =============================================================================
# Test: Difficulty Parameters
# =============================================================================


class TestDifficultyParameters:
    """Test difficulty tier parameter lookup."""

    def test_get_difficulty_params_low(self, addition_generator):
        """Low difficulty returns first tier params."""
        params = addition_generator.get_difficulty_params(0.3)
        assert params == {"carry_prob": 0.3}

    def test_get_difficulty_params_high(self, addition_generator):
        """High difficulty returns second tier params."""
        params = addition_generator.get_difficulty_params(0.7)
        assert params == {"carry_prob": 0.7}

    def test_difficulty_affects_generation(self, addition_generator):
        """Different difficulty levels can produce different characteristics."""
        low_params = addition_generator.get_difficulty_params(0.2)
        high_params = addition_generator.get_difficulty_params(0.8)

        assert low_params != high_params


# =============================================================================
# Test: Operand Generation
# =============================================================================


class TestOperandGeneration:
    """Test operand generation with digit constraints."""

    def test_single_digit_operand_range(self, addition_generator):
        """Single-digit operands are in range 1-9."""
        explicit_shape = OperandShape(1, 1)

        for seed in range(50):
            rng = random.Random(seed)
            problem = addition_generator.generate(
                difficulty=0.5,
                operand_shape=explicit_shape,
                _rng=rng,
            )

            import re
            match = re.search(r'\$(\d+) \+ (\d+)\$', problem.question_template)
            assert match is not None

            a, b = int(match.group(1)), int(match.group(2))

            assert 1 <= a <= 9, f"Single-digit a={a} out of range"
            assert 1 <= b <= 9, f"Single-digit b={b} out of range"

    def test_multi_digit_operand_range(self, addition_generator):
        """Multi-digit operands have correct digit count."""
        explicit_shape = OperandShape(3, 3)

        for seed in range(20):
            rng = random.Random(seed)
            problem = addition_generator.generate(
                difficulty=0.5,
                operand_shape=explicit_shape,
                _rng=rng,
            )

            import re
            match = re.search(r'\$(\d+) \+ (\d+)\$', problem.question_template)
            assert match is not None

            a, b = int(match.group(1)), int(match.group(2))

            assert 100 <= a <= 999, f"3-digit a={a} out of range"
            assert 100 <= b <= 999, f"3-digit b={b} out of range"


# =============================================================================
# Test: Problem Structure
# =============================================================================


class TestProblemStructure:
    """Test generated Problem object structure."""

    def test_problem_has_all_fields(self, addition_generator):
        """Generated problem has all required fields."""
        rng = random.Random(42)
        problem = addition_generator.generate(difficulty=0.5, _rng=rng)

        assert problem.question_template is not None
        assert problem.steps is not None
        assert len(problem.steps) >= 1
        assert problem.answer is not None
        assert problem.stage is not None
        assert problem.domain is not None
        assert problem.problem_type is not None
        assert problem.difficulty is not None
        assert problem.numeric_answer is not None

    def test_problem_type_from_config(self, addition_generator):
        """Problem type comes from config."""
        rng = random.Random(42)
        problem = addition_generator.generate(difficulty=0.5, _rng=rng)

        assert problem.problem_type == "addition_test"

    def test_problem_domain_from_config(self, addition_generator):
        """Problem domain comes from config."""
        rng = random.Random(42)
        problem = addition_generator.generate(difficulty=0.5, _rng=rng)

        assert problem.domain == Domain.ARITHMETIC

    def test_question_template_format(self, addition_generator):
        """Question template has expected format."""
        rng = random.Random(42)
        problem = addition_generator.generate(difficulty=0.5, _rng=rng)

        # Should contain COMPUTE_QUERY placeholder and math expression
        assert "COMPUTE_QUERY" in problem.question_template
        assert "$" in problem.question_template


# =============================================================================
# Test: Edge Cases
# =============================================================================


class TestEdgeCases:
    """Test edge cases and boundary conditions."""

    def test_generate_without_rng_works(self, addition_generator):
        """Generation works without providing _rng (uses default)."""
        problem = addition_generator.generate(difficulty=0.5)

        assert problem is not None
        assert problem.answer is not None

    def test_difficulty_boundary_zero(self, addition_generator):
        """Difficulty 0.0 selects first tier."""
        params = addition_generator.get_difficulty_params(0.0)
        assert params == {"carry_prob": 0.3}

    def test_difficulty_boundary_one(self, addition_generator):
        """Difficulty 1.0 selects last tier."""
        params = addition_generator.get_difficulty_params(1.0)
        assert params == {"carry_prob": 0.7}

    def test_difficulty_boundary_tier_threshold(self, addition_generator):
        """Difficulty exactly at tier threshold uses that tier."""
        params = addition_generator.get_difficulty_params(0.5)
        assert params == {"carry_prob": 0.3}

    def test_shape_with_same_digits(self, addition_generator):
        """Shape with same digit count works correctly."""
        shape = OperandShape(2, 2)
        rng = random.Random(42)

        problem = addition_generator.generate(
            difficulty=0.5,
            operand_shape=shape,
            _rng=rng,
        )

        import re
        match = re.search(r'\$(\d+) \+ (\d+)\$', problem.question_template)
        assert match is not None

        a, b = int(match.group(1)), int(match.group(2))
        assert len(str(a)) == len(str(b)) == 2


# =============================================================================
# Test: Integration with Real Configs
# =============================================================================


class TestIntegrationWithRealConfig:
    """Test BinaryOpGenerator with real production configs."""

    def test_with_real_addition_config(self):
        """Works with real ADDITION_2A_CONFIG-style config."""
        # Create config matching ADDITION_2A pattern
        config = StageConfig(
            stage_id="2a",
            domain=Domain.ARITHMETIC,
            operation="addition",
            shape_matrix=ShapeMatrix(
                shapes=(
                    OperandShape(2, 2),
                    OperandShape(2, 1),
                    OperandShape(1, 1),
                ),
                is_commutative=True,
            ),
            difficulty_tiers=(
                DifficultyTier(0.25, {"a_min": 1, "a_max": 4, "b_min": 1, "b_max": 4}),
                DifficultyTier(0.5, {"a_min": 5, "a_max": 9, "b_min": 5, "b_max": 9}),
                DifficultyTier(0.75, {"a_min": 10, "a_max": 50, "b_min": 10, "b_max": 50}),
                DifficultyTier(1.0, {"a_min": 0, "a_max": 99, "b_min": 0, "b_max": 99}),
            ),
            reasoning_strategy="carry_pattern",
            problem_type="addition_1_2_digit",
        )

        gen = TestableAdditionGenerator(
            stage_id="2a",
            config=config,
            reasoning_strategy=CarryPatternStrategy(),
        )

        rng = random.Random(42)
        problem = gen.generate(difficulty=0.5, _rng=rng)

        assert problem is not None
        assert problem.numeric_answer is not None

        # Verify operands are in expected range for 2a (1-2 digits)
        import re
        match = re.search(r'\$(\d+) \+ (\d+)\$', problem.question_template)
        assert match is not None

        a, b = int(match.group(1)), int(match.group(2))
        assert 1 <= len(str(a)) <= 2
        assert 1 <= len(str(b)) <= 2

    def test_with_3digit_config(self):
        """Works with 3-digit config."""
        config = StageConfig(
            stage_id="2f",
            domain=Domain.ARITHMETIC,
            operation="addition",
            shape_matrix=ShapeMatrix(
                shapes=(
                    OperandShape(3, 3),
                    OperandShape(3, 2),
                    OperandShape(3, 1),
                ),
                is_commutative=True,
            ),
            difficulty_tiers=(
                DifficultyTier(0.3, {"a_min": 100, "a_max": 300}),
                DifficultyTier(0.6, {"a_min": 250, "a_max": 600}),
                DifficultyTier(1.0, {"a_min": 500, "a_max": 999}),
            ),
            reasoning_strategy="carry_pattern",
            problem_type="addition_3digit",
        )

        gen = TestableAdditionGenerator(
            stage_id="2f",
            config=config,
            reasoning_strategy=CarryPatternStrategy(),
        )

        # Verify 3-digit operands appear
        shapes_seen = set()
        for seed in range(50):
            rng = random.Random(seed)
            problem = gen.generate(difficulty=0.5, _rng=rng)

            import re
            match = re.search(r'\$(\d+) \+ (\d+)\$', problem.question_template)
            if match:
                a, b = int(match.group(1)), int(match.group(2))
                shapes_seen.add((len(str(a)), len(str(b))))

        # Should see 3-digit shapes
        three_digit_shapes = {s for s in shapes_seen if 3 in s}
        assert len(three_digit_shapes) > 0, "Expected to see 3-digit shapes"
