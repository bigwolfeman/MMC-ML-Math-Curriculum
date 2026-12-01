"""
tests.test_shape_coverage
=========================

Shape coverage tests for arithmetic generators.

These tests verify that generators produce all required operand shape combinations
as defined in their shape matrices. This ensures complete coverage of digit
combinations for training data generation.

Test Categories:
1. test_shape_coverage - Verifies all expected shapes appear for each generator
2. test_commutation_coverage - For commutative ops, verifies both orderings appear
3. test_shape_distribution - Statistical test for shape distribution (optional)

Usage:
    PYTHONPATH=src pytest tests/test_shape_coverage.py -v
"""

import re
import random
import sys
from pathlib import Path
from typing import Dict, List, Set, Tuple, Optional
from collections import defaultdict

import pytest

# Add src to path for imports
PROJECT_ROOT = Path(__file__).parent.parent
sys.path.insert(0, str(PROJECT_ROOT / "src"))

from olympiad_data.generators.registry import GeneratorRegistry
from expected_shapes import (
    EXPECTED_SHAPES,
    COMMUTATIVE_GENERATORS,
    VARIABLE_SHAPE_GENERATORS,
    get_expected_shapes,
    is_commutative_generator,
    is_variable_shape_generator,
    Shape,
)


# =============================================================================
# Helper Functions
# =============================================================================


def extract_operands(question_template: str) -> Tuple[int, int]:
    """
    Extract numeric operands from a question template.

    Handles various formats:
    - Arithmetic: "$47 + 38$", "$123 * 45$"
    - Comparison: "$75 \\geq 43$", "$96 \\lt 95$"
    - Division with commas: "$9,360 / 36$"
    - Negative numbers: "$-15 + 23$"

    Args:
        question_template: The question string containing math expression

    Returns:
        Tuple of (first_operand, second_operand)

    Raises:
        ValueError: If operands cannot be extracted
    """
    # Find the math expression (between $ signs)
    match = re.search(r'\$([^$]+)\$', question_template)
    if not match:
        raise ValueError(f"No math expression found in: {question_template}")

    expr = match.group(1)

    # Remove commas from numbers (e.g., "9,360" -> "9360")
    expr = expr.replace(',', '')

    # Extract numbers (including negatives, but handle LaTeX minus \u2212 and ASCII -)
    # Pattern matches optional minus sign followed by digits
    numbers = re.findall(r'(?<![0-9])-?\d+', expr)

    if len(numbers) < 2:
        # Try alternative pattern for expressions with operators between numbers
        # This handles cases where negative signs might be parsed differently
        numbers = re.findall(r'-?\d+', expr)

    if len(numbers) < 2:
        raise ValueError(f"Expected 2 operands, found {len(numbers)} in: {expr}")

    return int(numbers[0]), int(numbers[1])


def extract_shape(question_template: str) -> Shape:
    """
    Extract operand digit counts from a question template.

    Args:
        question_template: The question string containing math expression

    Returns:
        Tuple of (a_digits, b_digits) representing digit counts
    """
    a, b = extract_operands(question_template)
    a_digits = len(str(abs(a)))
    b_digits = len(str(abs(b)))
    return (a_digits, b_digits)


def generate_problems_with_shapes(
    generator_name: str,
    num_problems: int = 500,
    seed: int = 42,
    difficulty: float = 0.5,
) -> Dict[Shape, int]:
    """
    Generate problems and collect shape statistics.

    Args:
        generator_name: Registry name of the generator
        num_problems: Number of problems to generate
        seed: RNG seed for reproducibility
        difficulty: Difficulty level for generation

    Returns:
        Dictionary mapping shape tuples to occurrence counts
    """
    generator = GeneratorRegistry.get(generator_name)
    rng = random.Random(seed)
    shape_counts: Dict[Shape, int] = defaultdict(int)

    for _ in range(num_problems):
        try:
            problem = generator.generate(difficulty=difficulty, _rng=rng)
            shape = extract_shape(problem.question_template)
            shape_counts[shape] += 1
        except (ValueError, AttributeError) as e:
            # Skip problems that can't be parsed (complex expressions, etc.)
            continue

    return dict(shape_counts)


def generate_problems_with_operand_pairs(
    generator_name: str,
    num_problems: int = 500,
    seed: int = 42,
    difficulty: float = 0.5,
) -> List[Tuple[int, int]]:
    """
    Generate problems and collect operand pairs.

    Args:
        generator_name: Registry name of the generator
        num_problems: Number of problems to generate
        seed: RNG seed for reproducibility
        difficulty: Difficulty level for generation

    Returns:
        List of (a, b) operand pairs
    """
    generator = GeneratorRegistry.get(generator_name)
    rng = random.Random(seed)
    operand_pairs: List[Tuple[int, int]] = []

    for _ in range(num_problems):
        try:
            problem = generator.generate(difficulty=difficulty, _rng=rng)
            a, b = extract_operands(problem.question_template)
            operand_pairs.append((a, b))
        except (ValueError, AttributeError):
            continue

    return operand_pairs


# =============================================================================
# Test Fixtures
# =============================================================================


@pytest.fixture
def deterministic_rng():
    """Create a deterministic RNG for reproducible tests."""
    def _make_rng(seed: int = 42) -> random.Random:
        return random.Random(seed)
    return _make_rng


# =============================================================================
# Shape Coverage Tests
# =============================================================================


# Get generators that have expected shapes defined
GENERATORS_WITH_SHAPES = [
    name for name in EXPECTED_SHAPES.keys()
    if name not in VARIABLE_SHAPE_GENERATORS
]


@pytest.mark.parametrize("generator_name", GENERATORS_WITH_SHAPES)
def test_shape_coverage(generator_name: str):
    """
    Test that a generator produces all expected shapes.

    This test generates a large number of problems and verifies that all
    shapes in the expected shape matrix appear at least once.

    Args:
        generator_name: Registry name of the generator to test
    """
    expected_shapes = set(get_expected_shapes(generator_name))

    # Skip if no shapes defined
    if not expected_shapes:
        pytest.skip(f"No expected shapes defined for {generator_name}")

    # Generate problems and collect shapes
    shape_counts = generate_problems_with_shapes(
        generator_name,
        num_problems=1000,  # Generate enough to cover all shapes
        seed=42,
        difficulty=0.5,
    )

    observed_shapes = set(shape_counts.keys())

    # Check coverage
    missing_shapes = expected_shapes - observed_shapes
    unexpected_shapes = observed_shapes - expected_shapes

    # Build detailed error message
    if missing_shapes:
        error_msg = f"\n{generator_name}: Missing shapes: {sorted(missing_shapes)}"
        error_msg += f"\nExpected: {sorted(expected_shapes)}"
        error_msg += f"\nObserved: {sorted(observed_shapes)}"
        error_msg += f"\nShape counts: {dict(sorted(shape_counts.items()))}"
        pytest.fail(error_msg)

    # Optionally warn about unexpected shapes (not a failure)
    if unexpected_shapes:
        import warnings
        warnings.warn(
            f"{generator_name}: Unexpected shapes observed: {sorted(unexpected_shapes)}"
        )


# =============================================================================
# Commutation Coverage Tests
# =============================================================================


# Get commutative generators that have asymmetric shapes
COMMUTATIVE_GENERATORS_WITH_ASYMMETRIC_SHAPES = [
    name for name in COMMUTATIVE_GENERATORS
    if name in EXPECTED_SHAPES
    and any(s[0] != s[1] for s in get_expected_shapes(name))
]


@pytest.mark.parametrize("generator_name", COMMUTATIVE_GENERATORS_WITH_ASYMMETRIC_SHAPES)
def test_commutation_coverage(generator_name: str):
    """
    Test that commutative generators produce both orderings.

    For commutative operations (addition, multiplication), this test verifies
    that asymmetric shapes (e.g., 3x1) produce both orderings:
    - 3-digit OP 1-digit (e.g., 456 + 7)
    - 1-digit OP 3-digit (e.g., 7 + 456)

    Args:
        generator_name: Registry name of the commutative generator to test
    """
    expected_shapes = get_expected_shapes(generator_name)

    # Find asymmetric shape pairs
    asymmetric_pairs: Set[Tuple[Shape, Shape]] = set()
    for shape in expected_shapes:
        a, b = shape
        if a != b:
            commuted = (b, a)
            if shape < commuted:  # Avoid duplicates
                asymmetric_pairs.add((shape, commuted))

    if not asymmetric_pairs:
        pytest.skip(f"No asymmetric shapes for {generator_name}")

    # Generate problems and collect shapes
    shape_counts = generate_problems_with_shapes(
        generator_name,
        num_problems=1000,
        seed=42,
        difficulty=0.5,
    )

    observed_shapes = set(shape_counts.keys())

    # Check that both orderings appear for each asymmetric pair
    missing_orderings = []
    for shape, commuted in asymmetric_pairs:
        shape_present = shape in observed_shapes
        commuted_present = commuted in observed_shapes

        if not shape_present and not commuted_present:
            missing_orderings.append(f"Neither {shape} nor {commuted}")
        elif not shape_present:
            missing_orderings.append(f"Missing original: {shape}")
        elif not commuted_present:
            missing_orderings.append(f"Missing commuted: {commuted}")

    if missing_orderings:
        error_msg = f"\n{generator_name}: Commutation coverage failures:"
        for msg in missing_orderings:
            error_msg += f"\n  - {msg}"
        error_msg += f"\nObserved shapes: {sorted(observed_shapes)}"
        error_msg += f"\nShape counts: {dict(sorted(shape_counts.items()))}"
        pytest.fail(error_msg)


# =============================================================================
# Edge Case Tests for Boundary Values
# =============================================================================


@pytest.mark.parametrize("generator_name", GENERATORS_WITH_SHAPES[:5])  # Test subset
def test_boundary_values(generator_name: str):
    """
    Test that generators produce values at digit boundaries.

    For example, a 2-digit generator should produce values near 10 and 99,
    not just values in the middle of the range.

    This is a basic sanity check, not an exhaustive boundary test.
    """
    operand_pairs = generate_problems_with_operand_pairs(
        generator_name,
        num_problems=200,
        seed=42,
        difficulty=0.5,
    )

    if not operand_pairs:
        pytest.skip(f"Could not extract operands from {generator_name}")

    # Collect all operand values
    all_operands = []
    for a, b in operand_pairs:
        all_operands.extend([abs(a), abs(b)])

    min_val = min(all_operands)
    max_val = max(all_operands)

    # Basic sanity check: should have some range of values
    assert max_val > min_val, f"{generator_name}: All operands are the same value"


# =============================================================================
# Statistical Shape Distribution Test (Optional)
# =============================================================================


@pytest.mark.parametrize("generator_name", GENERATORS_WITH_SHAPES[:5])
def test_shape_distribution_not_degenerate(generator_name: str):
    """
    Test that shape distribution is not degenerate (single shape dominating).

    For generators with multiple shapes, we expect reasonable distribution
    across shapes, not just one shape appearing 99% of the time.

    This is a soft test - it warns but doesn't fail on minor imbalances.
    """
    expected_shapes = get_expected_shapes(generator_name)

    if len(expected_shapes) <= 1:
        pytest.skip(f"Only one shape defined for {generator_name}")

    shape_counts = generate_problems_with_shapes(
        generator_name,
        num_problems=500,
        seed=42,
        difficulty=0.5,
    )

    total = sum(shape_counts.values())
    if total == 0:
        pytest.skip(f"No shapes extracted for {generator_name}")

    # Check that no single shape dominates excessively
    for shape, count in shape_counts.items():
        proportion = count / total
        # Warn if any shape is more than 95% of all problems
        if proportion > 0.95 and len(expected_shapes) > 1:
            import warnings
            warnings.warn(
                f"{generator_name}: Shape {shape} dominates with {proportion:.1%} of problems"
            )


# =============================================================================
# Smoke Test: All Generators Can Generate
# =============================================================================


@pytest.mark.parametrize("generator_name", list(EXPECTED_SHAPES.keys()))
def test_generator_can_generate(generator_name: str):
    """
    Smoke test: verify each generator can produce problems without error.
    """
    generator = GeneratorRegistry.get(generator_name)
    rng = random.Random(42)

    # Generate a few problems
    for i in range(5):
        problem = generator.generate(difficulty=0.5, _rng=rng)
        assert problem is not None
        assert problem.question_template
        assert problem.answer


# =============================================================================
# Integration Test: Shape Coverage Summary
# =============================================================================


def test_shape_coverage_summary():
    """
    Integration test that generates a summary of shape coverage across all generators.

    This test always passes but provides diagnostic output about coverage.
    """
    coverage_report: Dict[str, Dict] = {}

    for generator_name in list(EXPECTED_SHAPES.keys())[:10]:  # Limit for speed
        expected = set(get_expected_shapes(generator_name))
        if not expected:
            continue

        shape_counts = generate_problems_with_shapes(
            generator_name,
            num_problems=200,
            seed=42,
        )

        observed = set(shape_counts.keys())
        coverage_report[generator_name] = {
            "expected": len(expected),
            "observed": len(observed),
            "missing": list(expected - observed),
            "extra": list(observed - expected),
            "coverage_pct": len(observed & expected) / len(expected) * 100 if expected else 100,
        }

    # Print summary (visible with pytest -v)
    print("\n=== Shape Coverage Summary ===")
    for name, report in coverage_report.items():
        status = "PASS" if report["coverage_pct"] == 100 else "PARTIAL"
        print(f"{name}: {status} ({report['coverage_pct']:.0f}% coverage)")
        if report["missing"]:
            print(f"  Missing: {report['missing']}")

    # This test always passes - it's for diagnostics
    assert True
