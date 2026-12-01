#!/usr/bin/env python3
"""
Generate golden reference test data for generator refactoring.

This script generates 100 problems for each of the 32 substage_basic generators
with fixed seeds (0-99) and stores them as JSON files for regression testing.

Usage:
    # Generate all golden references
    python scripts/generate_golden_refs.py

    # Generate for a single generator (for testing)
    python scripts/generate_golden_refs.py --generator addition_substage_2a

    # Verify determinism by comparing two runs
    python scripts/generate_golden_refs.py --verify

Known Issues:
    - Some generators may have minor formatting variations (e.g., multiplication
      symbols: * vs × vs \\times) that don't affect mathematical correctness.
      The important parts (answers, steps, numeric_answer) remain deterministic.

Author: Generator Refactor Project
Date: 2026-02-01
"""

import argparse
import json
import random
import sys
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Dict, List

PROJECT_ROOT = Path(__file__).resolve().parent.parent

# Add src to path
sys.path.insert(0, str(PROJECT_ROOT / "src"))

from olympiad_data.generators.registry import GeneratorRegistry


# List of 21 generators that exist (11 deprecated generators removed)
SUBSTAGE_GENERATORS = [
    "addition_substage_2a",
    "subtraction_substage_2b",
    "multiplication_substage_2c",
    "multiplication_2x2_2c2",
    "multiplication_3x1_2c3",
    "multiplication_2x3_2c4",
    "division_substage_2d",
    "modulus_substage_2e",
    "addition_3digit_2f",
    "subtraction_3digit_2g",
    "addition_4digit_2h",
    "subtraction_4digit_2i",
    "multiplication_3digit_2j",
    "division_3digit_2k",
    "multiplication_4digit_2l",
    "division_4digit_2m",
    "mixed_add_sub_3digit_2n",
    "comparison_2u",
    "comparison_2v",
    "comparison_2w",
    "comparison_2x",
]


def generate_problem_data(generator_name: str, seed: int, difficulty: float = 0.5) -> Dict[str, Any]:
    """
    Generate a single problem with deterministic RNG.

    Args:
        generator_name: Name of the generator to use
        seed: Random seed for reproducibility
        difficulty: Problem difficulty (0.0 to 1.0)

    Returns:
        Dict containing problem data with expected outputs
    """
    gen = GeneratorRegistry.get(generator_name)

    # Create seeded RNG for v2 generators (they use _rng parameter)
    # Also set global random seed for v1 generators and symbol spinning
    rng = random.Random(seed)
    random.seed(seed)

    problem = gen.generate(difficulty=difficulty, _rng=rng)

    # Extract step data
    steps = [
        {
            "content": step.content,
            "operation": step.operation,
        }
        for step in problem.steps
    ]

    return {
        "question_template": problem.question_template,
        "answer": problem.answer,
        "numeric_answer": problem.numeric_answer,
        "step_count": len(problem.steps),
        "steps": steps,
    }


def generate_golden_reference(
    generator_name: str,
    num_problems: int = 100,
    difficulty: float = 0.5,
    output_dir: Path = None,
) -> Dict[str, Any]:
    """
    Generate golden reference data for a single generator.

    Args:
        generator_name: Name of the generator
        num_problems: Number of problems to generate
        difficulty: Problem difficulty
        output_dir: Directory to save JSON file (if None, returns data only)

    Returns:
        Dict containing all generated problems
    """
    print(f"Generating {num_problems} problems for {generator_name}...")

    problems = []
    for i in range(num_problems):
        try:
            problem_data = generate_problem_data(generator_name, seed=i, difficulty=difficulty)
            problems.append({
                "index": i,
                "seed": i,
                "difficulty": difficulty,
                "expected": problem_data,
            })
        except Exception as e:
            print(f"  ERROR on seed {i}: {e}")
            raise

    golden_data = {
        "generator_name": generator_name,
        "generated_at": datetime.now(timezone.utc).isoformat(),
        "python_version": f"{sys.version_info.major}.{sys.version_info.minor}.{sys.version_info.micro}",
        "num_problems": num_problems,
        "difficulty": difficulty,
        "problems": problems,
    }

    # Save to file if output_dir provided
    if output_dir:
        output_dir.mkdir(parents=True, exist_ok=True)
        output_file = output_dir / f"{generator_name}.json"

        with open(output_file, 'w') as f:
            json.dump(golden_data, f, indent=2)

        print(f"  Saved to {output_file}")

    return golden_data


def generate_all_golden_refs(
    output_dir: Path = None,
    generators: List[str] = None,
) -> None:
    """
    Generate golden references for all substage generators.

    Args:
        output_dir: Directory to save JSON files
        generators: List of generator names (defaults to all SUBSTAGE_GENERATORS)
    """
    if output_dir is None:
        output_dir = PROJECT_ROOT / "tests" / "golden"

    if generators is None:
        generators = SUBSTAGE_GENERATORS

    print(f"Generating golden references for {len(generators)} generators")
    print(f"Output directory: {output_dir}")
    print()

    success_count = 0
    failed = []

    for i, gen_name in enumerate(generators, 1):
        try:
            print(f"[{i}/{len(generators)}] {gen_name}")
            generate_golden_reference(gen_name, output_dir=output_dir)
            success_count += 1
        except Exception as e:
            print(f"  FAILED: {e}")
            failed.append((gen_name, str(e)))

    print()
    print(f"Summary: {success_count}/{len(generators)} succeeded")
    if failed:
        print(f"\nFailed generators:")
        for name, error in failed:
            print(f"  - {name}: {error}")


def verify_determinism(
    generator_name: str,
    num_problems: int = 100,
) -> bool:
    """
    Verify that a generator produces identical output on repeated runs.

    Args:
        generator_name: Name of the generator to test
        num_problems: Number of problems to generate per run

    Returns:
        True if both runs are identical, False otherwise
    """
    print(f"Verifying determinism for {generator_name}...")

    # Generate twice
    run1 = generate_golden_reference(generator_name, num_problems, output_dir=None)
    run2 = generate_golden_reference(generator_name, num_problems, output_dir=None)

    # Remove timestamps for comparison
    run1.pop("generated_at", None)
    run2.pop("generated_at", None)

    # Compare
    if run1 == run2:
        print(f"  ✓ PASS: Generator is deterministic")
        return True
    else:
        print(f"  ✗ FAIL: Generator output differs between runs")
        # Find differences
        for i, (p1, p2) in enumerate(zip(run1["problems"], run2["problems"])):
            if p1 != p2:
                print(f"    First difference at problem {i}:")
                print(f"      Run 1: {p1['expected']['question_template'][:80]}")
                print(f"      Run 2: {p2['expected']['question_template'][:80]}")
                break
        return False


def verify_all_determinism(generators: List[str] = None) -> None:
    """
    Verify determinism for all generators.

    Args:
        generators: List of generator names (defaults to all SUBSTAGE_GENERATORS)
    """
    if generators is None:
        generators = SUBSTAGE_GENERATORS

    print(f"Verifying determinism for {len(generators)} generators")
    print()

    passed = []
    failed = []

    for i, gen_name in enumerate(generators, 1):
        print(f"[{i}/{len(generators)}] ", end="")
        try:
            if verify_determinism(gen_name):
                passed.append(gen_name)
            else:
                failed.append(gen_name)
        except Exception as e:
            print(f"  ERROR: {e}")
            failed.append(gen_name)
        print()

    print(f"Summary: {len(passed)}/{len(generators)} passed")
    if failed:
        print(f"\nFailed generators:")
        for name in failed:
            print(f"  - {name}")


def main():
    parser = argparse.ArgumentParser(
        description="Generate golden reference data for generator refactoring",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  # Generate all golden references
  python scripts/generate_golden_refs.py

  # Generate for a single generator
  python scripts/generate_golden_refs.py --generator addition_substage_2a

  # Verify determinism
  python scripts/generate_golden_refs.py --verify

  # Verify specific generator
  python scripts/generate_golden_refs.py --verify --generator addition_substage_2a
        """,
    )

    parser.add_argument(
        "--generator",
        "-g",
        help="Generate for a single generator only (for testing)",
    )

    parser.add_argument(
        "--verify",
        "-v",
        action="store_true",
        help="Verify determinism by comparing two runs",
    )

    parser.add_argument(
        "--output-dir",
        "-o",
        type=Path,
        default=PROJECT_ROOT / "tests" / "golden",
        help="Output directory for golden reference files",
    )

    parser.add_argument(
        "--num-problems",
        "-n",
        type=int,
        default=100,
        help="Number of problems to generate per generator (default: 100)",
    )

    args = parser.parse_args()

    # Determine which generators to process
    generators = [args.generator] if args.generator else SUBSTAGE_GENERATORS

    if args.verify:
        # Verify determinism
        verify_all_determinism(generators)
    else:
        # Generate golden references
        generate_all_golden_refs(args.output_dir, generators)


if __name__ == "__main__":
    main()
