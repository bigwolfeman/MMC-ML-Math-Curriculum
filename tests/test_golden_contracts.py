"""
Golden Contract Tests for Problem Generators.

This test suite ensures that problem generators produce consistent output
across code changes. Each generator has a golden reference file containing
100 problems generated with specific seeds. The tests regenerate these problems
and verify they match exactly.

Golden files are stored in tests/golden/ and named {generator_name}.json.
Each file contains:
- generator_name: The registered generator name
- generated_at: Timestamp when golden file was created
- num_problems: Number of problems (100)
- difficulty: Difficulty level used (0.5)
- problems: List of problem data with seed and expected output

The test compares:
- question_template (exact string match)
- answer (exact string match)
- numeric_answer (float comparison with tolerance)
- step_count (exact match)
- steps (content and operation for each step)
"""

import json
import random
import sys
from pathlib import Path
from typing import Any, Dict, List

import pytest

# Add src to path for imports
PROJECT_ROOT = Path(__file__).parent.parent
sys.path.insert(0, str(PROJECT_ROOT / "src"))

from olympiad_data.generators.registry import GeneratorRegistry


# Constants
GOLDEN_DIR = Path(__file__).parent / "golden"
NUMERIC_TOLERANCE = 1e-6


def normalize_symbols(s: str) -> str:
    """
    Normalize math symbols for comparison.

    Converts all variants of math operators to their canonical forms:
    - Multiplication: \\times, * -> ×
    - Division: \\div, / -> ÷
    - Dot: \\cdot -> ·
    - Less than: \\lt, < -> <
    - Greater than: \\gt, > -> >
    - Less than or equal: \\leq, <=, ≤ -> <=
    - Greater than or equal: \\geq, >=, ≥ -> >=
    - Not equal: \\neq, !=, ≠ -> !=
    - Equal: ==, = -> =
    - Modulus: \\mod, mod, % -> %

    This handles the symbol spinning feature where generators randomly
    select from equivalent symbol representations.
    """
    # Normalize multiplication: \times, * -> ×
    s = s.replace(r'\times', '×')
    s = s.replace('*', '×')

    # Normalize division: \div, / -> ÷
    s = s.replace(r'\div', '÷')
    s = s.replace('/', '÷')

    # Normalize dot: \cdot -> ·
    s = s.replace(r'\cdot', '·')

    # Normalize comparison operators - order matters to avoid partial replacements
    # First handle LaTeX forms with backslashes
    s = s.replace(r'\leq', '<=')
    s = s.replace(r'\geq', '>=')
    s = s.replace(r'\neq', '!=')
    s = s.replace(r'\lt', '<')
    s = s.replace(r'\gt', '>')

    # Then handle Unicode symbols
    s = s.replace('≤', '<=')
    s = s.replace('≥', '>=')
    s = s.replace('≠', '!=')

    # Normalize equality: == -> = (single equals)
    s = s.replace('==', '=')

    # Normalize modulus: \mod, \bmod, mod -> %
    s = s.replace(r'\bmod', '%')
    s = s.replace(r'\mod', '%')
    s = s.replace(' mod ', ' % ')

    return s


def get_all_golden_files() -> List[Path]:
    """Get all golden JSON files from the golden directory."""
    if not GOLDEN_DIR.exists():
        return []
    return sorted(GOLDEN_DIR.glob("*.json"))


def load_golden_file(golden_file: Path) -> Dict[str, Any]:
    """Load and parse a golden reference JSON file."""
    with open(golden_file, "r") as f:
        return json.load(f)


def compare_steps(expected_steps: List[Dict], actual_steps: tuple) -> List[str]:
    """
    Compare expected and actual reasoning steps.

    Returns:
        List of error messages (empty if all steps match)
    """
    errors = []

    if len(expected_steps) != len(actual_steps):
        errors.append(
            f"Step count mismatch: expected {len(expected_steps)}, "
            f"got {len(actual_steps)}"
        )
        return errors

    for i, (expected, actual) in enumerate(zip(expected_steps, actual_steps)):
        # Normalize symbols in step content for comparison
        expected_content = normalize_symbols(expected["content"])
        actual_content = normalize_symbols(actual.content)
        if expected_content != actual_content:
            errors.append(
                f"Step {i} content mismatch:\n"
                f"  Expected: {expected['content']}\n"
                f"  Got:      {actual.content}"
            )

        if expected["operation"] != actual.operation:
            errors.append(
                f"Step {i} operation mismatch:\n"
                f"  Expected: {expected['operation']}\n"
                f"  Got:      {actual.operation}"
            )

    return errors


def compare_problem(
    generator_name: str,
    problem_index: int,
    seed: int,
    expected: Dict[str, Any],
) -> List[str]:
    """
    Regenerate a problem and compare it to expected output.

    Args:
        generator_name: Name of the generator to test
        problem_index: Index of problem in golden file (for error reporting)
        seed: Random seed to use for generation
        expected: Expected problem data from golden file

    Returns:
        List of error messages (empty if problem matches)
    """
    errors = []

    # Create seeded RNG for v2 generators (they use _rng parameter)
    # Also set global random seed for v1 generators and symbol spinning
    rng = random.Random(seed)
    random.seed(seed)

    # Get generator and regenerate problem
    try:
        generator = GeneratorRegistry.get(generator_name)
    except KeyError as e:
        return [f"Generator '{generator_name}' not found: {e}"]

    try:
        problem = generator.generate(difficulty=0.5, _rng=rng)
    except Exception as e:
        return [f"Failed to generate problem: {e}"]

    # Compare question_template (normalize symbols for comparison)
    expected_template = normalize_symbols(expected["question_template"])
    actual_template = normalize_symbols(problem.question_template)
    if expected_template != actual_template:
        errors.append(
            f"Question template mismatch:\n"
            f"  Expected: {expected['question_template']}\n"
            f"  Got:      {problem.question_template}"
        )

    # Compare answer
    if expected["answer"] != problem.answer:
        errors.append(
            f"Answer mismatch:\n"
            f"  Expected: {expected['answer']}\n"
            f"  Got:      {problem.answer}"
        )

    # Compare numeric_answer with tolerance
    if "numeric_answer" in expected:
        expected_numeric = expected["numeric_answer"]
        actual_numeric = problem.numeric_answer

        if expected_numeric is None and actual_numeric is not None:
            errors.append(
                f"Numeric answer mismatch: expected None, got {actual_numeric}"
            )
        elif expected_numeric is not None and actual_numeric is None:
            errors.append(
                f"Numeric answer mismatch: expected {expected_numeric}, got None"
            )
        elif expected_numeric is not None and actual_numeric is not None:
            if abs(expected_numeric - actual_numeric) > NUMERIC_TOLERANCE:
                errors.append(
                    f"Numeric answer mismatch:\n"
                    f"  Expected: {expected_numeric}\n"
                    f"  Got:      {actual_numeric}\n"
                    f"  Diff:     {abs(expected_numeric - actual_numeric)}"
                )

    # Compare step count
    expected_step_count = expected.get("step_count", len(expected.get("steps", [])))
    actual_step_count = len(problem.steps)
    if expected_step_count != actual_step_count:
        errors.append(
            f"Step count mismatch: expected {expected_step_count}, "
            f"got {actual_step_count}"
        )

    # Compare steps
    if "steps" in expected:
        step_errors = compare_steps(expected["steps"], problem.steps)
        errors.extend(step_errors)

    return errors


def get_generator_names_from_golden_files() -> List[str]:
    """Extract generator names from all golden files."""
    golden_files = get_all_golden_files()
    generator_names = []

    for golden_file in golden_files:
        data = load_golden_file(golden_file)
        generator_names.append(data["generator_name"])

    return generator_names


# Parametrize test over all generators that have golden files
@pytest.mark.parametrize(
    "generator_name",
    get_generator_names_from_golden_files(),
    ids=lambda name: name,
)
def test_golden_contract(generator_name: str):
    """
    Test that a generator produces output matching its golden reference.

    This test loads the golden reference file for the generator, regenerates
    all problems using the same seeds, and verifies that the output matches
    exactly. This ensures that code changes don't accidentally break
    generator behavior.
    """
    # Find golden file for this generator
    golden_file = GOLDEN_DIR / f"{generator_name}.json"

    if not golden_file.exists():
        pytest.fail(f"Golden file not found: {golden_file}")

    # Load golden reference
    golden_data = load_golden_file(golden_file)

    # Verify generator is registered
    if generator_name not in GeneratorRegistry.list_all():
        pytest.fail(
            f"Generator '{generator_name}' in golden file but not registered"
        )

    # Test each problem in the golden file
    problems = golden_data["problems"]
    all_errors = []

    for problem_data in problems:
        problem_index = problem_data["index"]
        seed = problem_data["seed"]
        expected = problem_data["expected"]

        errors = compare_problem(generator_name, problem_index, seed, expected)

        if errors:
            error_header = f"\nProblem {problem_index} (seed={seed}) failed:"
            all_errors.append(error_header)
            all_errors.extend(f"  - {err}" for err in errors)

    # Report all errors at once for easier debugging
    if all_errors:
        error_msg = "\n".join(all_errors)
        pytest.fail(
            f"Generator '{generator_name}' failed golden contract test:\n{error_msg}"
        )


def test_all_generators_have_golden_files():
    """
    Verify that all registered generators have golden reference files.

    This test helps identify missing golden files. It's expected to fail
    initially when new generators are added until golden files are created.
    """
    all_generators = set(GeneratorRegistry.list_all())
    golden_generators = set(get_generator_names_from_golden_files())

    missing = all_generators - golden_generators

    if missing:
        pytest.skip(
            f"Missing golden files for {len(missing)} generators:\n" +
            "\n".join(f"  - {name}" for name in sorted(missing))
        )


def test_golden_files_have_valid_generators():
    """
    Verify that all golden files reference registered generators.

    This test identifies stale golden files that reference generators
    that no longer exist or have been renamed.
    """
    all_generators = set(GeneratorRegistry.list_all())
    golden_generators = set(get_generator_names_from_golden_files())

    stale = golden_generators - all_generators

    if stale:
        pytest.fail(
            f"Found {len(stale)} golden files for non-existent generators:\n" +
            "\n".join(f"  - {name}" for name in sorted(stale))
        )
