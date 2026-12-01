#!/usr/bin/env python3
"""
Quick test script to verify the overfit-2 stage is properly configured.
Tests all key components without requiring torch or full training setup.
"""
import sys
sys.path.insert(0, 'src')

from olympiad_data.curriculum.fixed_dataset import get_fixed_dataset, OVERFIT_2_PROBLEMS
from olympiad_data.curriculum.stages import get_stage_config
from olympiad_data.curriculum.state import CurriculumState, get_next_stage


def test_fixed_dataset():
    """Test that the fixed dataset loads and cycles correctly."""
    print("=" * 60)
    print("TEST 1: Fixed Dataset")
    print("=" * 60)

    dataset = get_fixed_dataset('overfit-2')
    assert dataset is not None, "Failed to load overfit-2 dataset"
    assert len(dataset) == 20, f"Expected 20 problems, got {len(dataset)}"

    # Test cycling
    first_problem = dataset.get_next()
    for _ in range(19):
        dataset.get_next()

    # After 20 problems, should cycle back to first
    cycled_problem = dataset.get_next()
    assert first_problem.question == cycled_problem.question, "Dataset did not cycle correctly"

    print(f"✓ Dataset loads with {len(dataset)} problems")
    print(f"✓ Dataset cycles correctly")
    print()


def test_stage_config():
    """Test that the stage config is properly defined."""
    print("=" * 60)
    print("TEST 2: Stage Configuration")
    print("=" * 60)

    config = get_stage_config('overfit-2')

    # Verify key properties
    assert config.stage_id == 'overfit-2'
    assert config.parent_stage == 2
    assert config.name == 'Overfit Experiment (Mixed Stage 2 Operations)'
    assert config.min_problems_for_advancement == 10000, "Should never graduate"
    assert config.exclude_from_review == True, "Should not mix with other stages"
    assert len(config.allowed_operations) == 5, "Should have all 5 operations"

    print(f"✓ Stage ID: {config.stage_id}")
    print(f"✓ Parent Stage: {config.parent_stage}")
    print(f"✓ Name: {config.name}")
    print(f"✓ Operations: {sorted(config.allowed_operations)}")
    print(f"✓ Min Problems for Advancement: {config.min_problems_for_advancement}")
    print(f"✓ Exclude from Review: {config.exclude_from_review}")
    print()


def test_problem_distribution():
    """Test that problems are evenly distributed across operations."""
    print("=" * 60)
    print("TEST 3: Problem Distribution")
    print("=" * 60)

    # Count operations
    ops = {'add': 0, 'sub': 0, 'mul': 0, 'div': 0, 'mod': 0}
    for q, a, s in OVERFIT_2_PROBLEMS:
        if '+' in q:
            ops['add'] += 1
        elif '-' in q:
            ops['sub'] += 1
        elif 'times' in q:
            ops['mul'] += 1
        elif 'div' in q:
            ops['div'] += 1
        elif 'bmod' in q or 'mod' in q:
            ops['mod'] += 1

    # Verify 4 of each
    for op, count in ops.items():
        assert count == 4, f"Expected 4 {op} problems, got {count}"
        print(f"✓ {op.upper()}: {count} problems")

    print()


def test_curriculum_state():
    """Test that curriculum state handles overfit-2 correctly."""
    print("=" * 60)
    print("TEST 4: Curriculum State Integration")
    print("=" * 60)

    # Create state at overfit-2
    state = CurriculumState(current_stage='overfit-2')

    assert state.current_stage == 'overfit-2'

    # Verify it never advances (should raise ValueError)
    try:
        next_stage = get_next_stage('overfit-2')
        raise AssertionError("Overfit-2 should raise ValueError when trying to advance")
    except ValueError as e:
        assert "non-graduating experimental stage" in str(e)
        print(f"✓ Correctly prevents advancement: {e}")

    print(f"✓ Current Stage: {state.current_stage}")
    print()


def test_sample_problems():
    """Display sample problems from the dataset."""
    print("=" * 60)
    print("TEST 5: Sample Problems")
    print("=" * 60)

    dataset = get_fixed_dataset('overfit-2')

    # Show one from each operation type
    sample_indices = [0, 4, 8, 12, 16]  # First problem from each group

    for i in sample_indices:
        problem = dataset.problems[i]
        print(f"  {problem.question}")
        print(f"    → Answer: {problem.answer}")
        print(f"    → Steps: {len(problem.steps)}")
        print()


def main():
    """Run all tests."""
    print()
    print("╔" + "=" * 58 + "╗")
    print("║" + " " * 10 + "OVERFIT-2 STAGE VERIFICATION" + " " * 20 + "║")
    print("╚" + "=" * 58 + "╝")
    print()

    try:
        test_fixed_dataset()
        test_stage_config()
        test_problem_distribution()
        test_curriculum_state()
        test_sample_problems()

        print("=" * 60)
        print("✓ ALL TESTS PASSED")
        print("=" * 60)
        print()
        print("The overfit-2 stage is ready to use!")
        print()
        print("To train:")
        print("  python src/train_olympiad.py \\")
        print("    --start-stage overfit-2 \\")
        print("    --batch-size 32 \\")
        print("    --max-seq-len 128")
        print()

    except Exception as e:
        print()
        print("=" * 60)
        print("✗ TEST FAILED")
        print("=" * 60)
        print(f"Error: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)


if __name__ == "__main__":
    main()
