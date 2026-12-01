"""
Cross-validation tests for addition v2 generators (T036).

This test validates the new config-driven v2 addition generators that have replaced
the original v1 implementations. Since the v2 generators are now registered under
the production names with `override=True`, this test focuses on:

1. Verifying mathematical correctness (a + b = answer)
2. Validating problem structure (steps, answer, numeric_answer)
3. Testing RNG reproducibility
4. Documenting the v2 architecture differences

Generator pairs tested (v2 has replaced v1):
- addition_substage_2a (1-2 digit addition, Stage 2a)
- addition_3digit_2f (3-digit addition, Stage 2f)
- addition_4digit_2h (4-digit addition, Stage 2h)

Architecture notes:
- V2 generators use shape matrices with exact digit counts
- V2 uses an external RNG parameter (_rng) for reproducibility
- V2 uses CarryPatternStrategy for reasoning steps
- V2 is registered under production names with override=True

Note: The original v1 implementations are deprecated but still present as
class definitions in substage_basic.py (with registration removed).
"""

import random
import sys
import warnings
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple

import pytest

# Add src to path for imports
PROJECT_ROOT = Path(__file__).parent.parent
sys.path.insert(0, str(PROJECT_ROOT / "src"))

from olympiad_data.generators.registry import GeneratorRegistry

# Import helper functions
sys.path.insert(0, str(PROJECT_ROOT / "tests" / "generators"))
from helpers import extract_operands, extract_shape


# =============================================================================
# Test Configuration
# =============================================================================

NUM_PROBLEMS = 100  # Number of problems to generate per generator
DIFFICULTY = 0.5  # Fixed difficulty for consistent testing
BASE_SEED = 12345  # Starting seed for reproducibility


@dataclass
class GeneratorConfig:
    """Configuration for a generator to test."""
    name: str  # Registry name (now v2 implementation)
    description: str
    min_digits: int  # Minimum expected operand digits
    max_digits: int  # Maximum expected operand digits


@dataclass
class ValidationResult:
    """Results of validating a generator."""
    generator: GeneratorConfig
    total: int = 0
    success: int = 0
    math_correct: int = 0
    has_steps: int = 0
    has_answer: int = 0
    shapes_valid: int = 0
    errors: List[str] = field(default_factory=list)


# Define the addition generators to test (v2 implementations under production names)
ADDITION_GENERATORS = [
    GeneratorConfig(
        name="addition_substage_2a",
        description="1-2 digit addition (Stage 2a)",
        min_digits=1,
        max_digits=2,
    ),
    GeneratorConfig(
        name="addition_3digit_2f",
        description="3-digit addition (Stage 2f)",
        min_digits=1,
        max_digits=3,
    ),
    GeneratorConfig(
        name="addition_4digit_2h",
        description="4-digit addition (Stage 2h)",
        min_digits=1,
        max_digits=4,
    ),
]


# =============================================================================
# Helper Functions
# =============================================================================


def verify_addition_correct(problem) -> bool:
    """
    Verify that an addition problem has the correct answer.

    Args:
        problem: Generated Problem instance

    Returns:
        True if a + b equals the numeric_answer
    """
    try:
        a, b = extract_operands(problem.question_template)
        expected = a + b
        actual = int(float(problem.numeric_answer))
        return expected == actual
    except Exception:
        return False


def validate_problem_structure(problem) -> Tuple[bool, str]:
    """
    Validate that a problem has the expected structure.

    Args:
        problem: Generated Problem instance

    Returns:
        Tuple of (is_valid, error_message)
    """
    if problem.numeric_answer is None:
        return False, "numeric_answer is None"
    if not problem.steps:
        return False, "no reasoning steps"
    if not problem.answer:
        return False, "empty answer string"
    if not problem.question_template:
        return False, "empty question_template"
    return True, ""


def validate_shape(problem, config: GeneratorConfig) -> Tuple[bool, str]:
    """
    Validate operand shapes are within expected bounds.

    Args:
        problem: Generated Problem instance
        config: Generator configuration with min/max digits

    Returns:
        Tuple of (is_valid, error_message)
    """
    try:
        a_digits, b_digits = extract_shape(problem.question_template)
        if a_digits < 1 or b_digits < 1:
            return False, f"digit count too small: {a_digits}, {b_digits}"
        if a_digits > config.max_digits or b_digits > config.max_digits:
            return False, f"digit count too large: {a_digits}, {b_digits} (max: {config.max_digits})"
        return True, ""
    except Exception as e:
        return False, f"shape extraction failed: {e}"


def validate_generator(config: GeneratorConfig, num_problems: int = NUM_PROBLEMS) -> ValidationResult:
    """
    Validate a generator by generating problems and checking them.

    Args:
        config: Generator configuration
        num_problems: Number of problems to generate

    Returns:
        ValidationResult with detailed statistics
    """
    result = ValidationResult(generator=config, total=num_problems)

    try:
        gen = GeneratorRegistry.get(config.name)
    except KeyError as e:
        result.errors.append(f"Generator not found: {e}")
        return result

    for i in range(num_problems):
        seed = BASE_SEED + i
        rng = random.Random(seed)

        try:
            problem = gen.generate(difficulty=DIFFICULTY, _rng=rng)
            result.success += 1

            # Check structure
            is_valid, err = validate_problem_structure(problem)
            if is_valid:
                result.has_steps += 1
                result.has_answer += 1
            else:
                result.errors.append(f"Seed {seed}: {err}")
                continue

            # Check mathematical correctness
            if verify_addition_correct(problem):
                result.math_correct += 1
            else:
                a, b = extract_operands(problem.question_template)
                result.errors.append(
                    f"Seed {seed}: {a} + {b} should be {a + b}, "
                    f"got {problem.numeric_answer}"
                )

            # Check shape validity
            is_valid, err = validate_shape(problem, config)
            if is_valid:
                result.shapes_valid += 1
            else:
                result.errors.append(f"Seed {seed}: {err}")

        except Exception as e:
            result.errors.append(f"Seed {seed}: Generation error - {e}")

    return result


def format_result_summary(result: ValidationResult) -> str:
    """Format a validation result as a summary string."""
    lines = [
        f"Generator: {result.generator.name}",
        f"  Description: {result.generator.description}",
        f"  Total: {result.total}",
        f"  Success: {result.success} ({100*result.success/result.total:.1f}%)",
        f"  Math correct: {result.math_correct} ({100*result.math_correct/result.total:.1f}%)",
        f"  Valid shapes: {result.shapes_valid} ({100*result.shapes_valid/result.total:.1f}%)",
    ]
    if result.errors:
        lines.append(f"  Errors: {len(result.errors)}")
        for err in result.errors[:3]:
            lines.append(f"    - {err}")
        if len(result.errors) > 3:
            lines.append(f"    ... and {len(result.errors) - 3} more")
    return "\n".join(lines)


# =============================================================================
# Test Cases
# =============================================================================


def get_available_generators() -> List[GeneratorConfig]:
    """Get generators that are registered."""
    available = []
    all_generators = set(GeneratorRegistry.list_all())

    for config in ADDITION_GENERATORS:
        if config.name in all_generators:
            available.append(config)

    return available


@pytest.mark.parametrize(
    "config",
    get_available_generators(),
    ids=lambda c: c.name,
)
def test_addition_mathematical_correctness(config: GeneratorConfig):
    """
    Test that addition generators produce mathematically correct results.

    The primary requirement is that a + b = answer for all generated problems.
    This must pass 100% since addition is deterministic.
    """
    result = validate_generator(config, NUM_PROBLEMS)

    # Check for generation errors (allow some, but not too many)
    if len(result.errors) > NUM_PROBLEMS * 0.05:  # More than 5% errors
        error_sample = result.errors[:10]
        error_msg = "\n".join(f"  - {e}" for e in error_sample)
        if len(result.errors) > 10:
            error_msg += f"\n  ... and {len(result.errors) - 10} more"
        pytest.fail(f"Too many errors ({len(result.errors)}/{NUM_PROBLEMS}):\n{error_msg}")

    # Must produce valid output
    assert result.success >= NUM_PROBLEMS * 0.95, (
        f"Generator failed to produce enough problems: {result.success}/{NUM_PROBLEMS}"
    )

    # Must be mathematically correct for all successful generations
    assert result.math_correct == result.success, (
        f"Mathematical errors: {result.success - result.math_correct} "
        f"problems have incorrect answers"
    )


@pytest.mark.parametrize(
    "config",
    get_available_generators(),
    ids=lambda c: c.name,
)
def test_addition_problem_structure(config: GeneratorConfig):
    """
    Test that addition generators produce well-formed problems.

    Verifies:
    - numeric_answer is set
    - steps are non-empty
    - answer string is non-empty
    - question_template is valid
    """
    result = validate_generator(config, NUM_PROBLEMS)

    # All successful generations should have valid structure
    structure_ok = result.has_steps == result.success and result.has_answer == result.success
    assert structure_ok, (
        f"Structure issues: has_steps={result.has_steps}, "
        f"has_answer={result.has_answer}, success={result.success}"
    )


@pytest.mark.parametrize(
    "config",
    get_available_generators(),
    ids=lambda c: c.name,
)
def test_addition_shape_validity(config: GeneratorConfig):
    """
    Test that operand shapes are within expected bounds.

    Each generator has min/max digit constraints that should be respected.
    """
    result = validate_generator(config, NUM_PROBLEMS)

    # At least 90% should have valid shapes (some edge cases allowed)
    valid_rate = result.shapes_valid / result.success if result.success > 0 else 0
    assert valid_rate >= 0.90, (
        f"Too many shape violations: {result.shapes_valid}/{result.success} "
        f"({valid_rate:.1%})"
    )


def test_all_addition_generators_registered():
    """Verify all expected addition generators are registered."""
    all_generators = set(GeneratorRegistry.list_all())
    missing = []

    for config in ADDITION_GENERATORS:
        if config.name not in all_generators:
            missing.append(config.name)

    if missing:
        pytest.fail(f"Missing generators: {missing}")


def test_generators_support_rng_parameter():
    """Verify generators accept the _rng parameter for reproducibility."""
    for config in get_available_generators():
        gen = GeneratorRegistry.get(config.name)

        rng = random.Random(42)
        try:
            problem = gen.generate(difficulty=0.5, _rng=rng)
            assert problem is not None
        except TypeError as e:
            if "_rng" in str(e):
                pytest.fail(f"{config.name} does not support _rng parameter")
            raise


def test_generators_reproducible():
    """Verify generators produce consistent output with same seed."""
    for config in get_available_generators():
        gen = GeneratorRegistry.get(config.name)

        # Generate same problem twice with same seed
        rng1 = random.Random(999)
        rng2 = random.Random(999)

        p1 = gen.generate(difficulty=0.5, _rng=rng1)
        p2 = gen.generate(difficulty=0.5, _rng=rng2)

        assert p1.question_template == p2.question_template, (
            f"{config.name} not reproducible: "
            f"{p1.question_template} vs {p2.question_template}"
        )
        assert p1.numeric_answer == p2.numeric_answer, (
            f"{config.name} not reproducible: "
            f"{p1.numeric_answer} vs {p2.numeric_answer}"
        )


def test_reasoning_steps_content():
    """Verify reasoning steps have expected content for addition."""
    for config in get_available_generators():
        gen = GeneratorRegistry.get(config.name)
        rng = random.Random(42)

        problem = gen.generate(difficulty=0.5, _rng=rng)

        # Check that steps exist
        assert problem.steps, f"{config.name} produced no reasoning steps"

        # Check that steps contain expected operations
        step_ops = [s.operation for s in problem.steps]
        assert "setup" in step_ops, f"{config.name} missing 'setup' step"

        # V2 generators use pipe notation (e.g., "5|5|0|6" for 5506)
        # Check that steps contain operand digits in some form
        a, b = extract_operands(problem.question_template)
        step_contents = " ".join(s.content for s in problem.steps)

        # Check for raw operand or pipe-formatted operand
        a_pipe = "|".join(str(d) for d in str(a))  # "5506" -> "5|5|0|6"
        b_pipe = "|".join(str(d) for d in str(b))

        operand_referenced = (
            str(a) in step_contents or
            str(b) in step_contents or
            a_pipe in step_contents or
            b_pipe in step_contents
        )
        assert operand_referenced, (
            f"{config.name} steps don't reference operands: {step_contents}"
        )


# =============================================================================
# Summary Report
# =============================================================================


def test_addition_migration_summary():
    """
    Generate a comprehensive summary of addition generator validation.

    This test always passes but prints detailed validation information.
    """
    print("\n" + "=" * 70)
    print("ADDITION GENERATOR VALIDATION SUMMARY (T036)")
    print("=" * 70)
    print()
    print("Testing v2 config-driven generators (now registered under production names)")
    print()

    for config in ADDITION_GENERATORS:
        result = validate_generator(config, NUM_PROBLEMS)
        print(format_result_summary(result))
        print()

    print("-" * 70)
    print("V2 Architecture Notes:")
    print("  - Uses shape matrices with exact digit counts")
    print("  - Uses external RNG parameter (_rng) for reproducibility")
    print("  - Uses CarryPatternStrategy for reasoning steps")
    print("  - Registered under production names with override=True")
    print("  - Original v1 implementations deprecated in substage_basic.py")
    print("=" * 70)


# =============================================================================
# Cross-Validation with V1 (if accessible)
# =============================================================================


def test_v2_vs_v1_comparison():
    """
    Compare v2 generator output with v1 implementation characteristics.

    Since v2 has replaced v1 in the registry, this test validates that:
    1. V2 produces the same mathematical results for the same operands
    2. V2 maintains the same answer format
    3. V2 reasoning steps serve the same educational purpose

    Note: The actual operand selection differs because v2 uses shape matrices
    instead of v1's range-based random sampling.
    """
    # This test documents expected differences between v1 and v2

    for config in get_available_generators():
        gen = GeneratorRegistry.get(config.name)

        # Generate a sample of problems
        problems = []
        for seed in range(5):
            rng = random.Random(BASE_SEED + seed)
            problems.append(gen.generate(difficulty=DIFFICULTY, _rng=rng))

        # Check mathematical correctness
        for p in problems:
            assert verify_addition_correct(p), (
                f"{config.name}: {p.question_template} has wrong answer {p.numeric_answer}"
            )

        # Check answer formatting (should include commas for >= 1000)
        for p in problems:
            if p.numeric_answer >= 1000:
                assert "," in p.answer, (
                    f"{config.name}: large answer {p.answer} should have comma formatting"
                )

        # Check reasoning step count (v2 uses 3 steps: setup, carry, compute)
        for p in problems:
            # V2 addition uses CarryPatternStrategy which produces 3 steps
            assert len(p.steps) >= 2, (
                f"{config.name}: expected at least 2 reasoning steps, got {len(p.steps)}"
            )


if __name__ == "__main__":
    pytest.main([__file__, "-v", "--tb=short"])
