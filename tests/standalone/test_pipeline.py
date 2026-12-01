#!/usr/bin/env python3
"""
End-to-end test of the olympiad_data library pipeline.

Tests: Generator → Spinner → Formatter
"""

import sys
sys.path.insert(0, "src")

from olympiad_data.generators.registry import GeneratorRegistry
from olympiad_data.generators.arithmetic.addition import (
    SingleDigitAdditionGenerator,
    MultiDigitAdditionGenerator,
)
from olympiad_data.generators.arithmetic.subtraction import (
    SingleDigitSubtractionGenerator,
    MultiDigitSubtractionGenerator,
)
from olympiad_data.generators.arithmetic.multiplication import (
    SingleDigitMultiplicationGenerator,
    MultiDigitMultiplicationGenerator,
)
from olympiad_data.generators.arithmetic.division import (
    SingleDigitDivisionGenerator,
    MultiDigitDivisionGenerator,
)
from olympiad_data.generators.arithmetic.mixed import OrderOfOperationsGenerator

from olympiad_data.language.spinner import WordSpinner
from olympiad_data.language.banks import PHRASE_BANKS
from olympiad_data.core.formatter import ProblemFormatter
from olympiad_data.core.types import Domain, Problem, SpunProblem, ReasoningStep


def test_registry():
    """Test that generators are registered correctly."""
    print("=" * 60)
    print("Testing Generator Registry")
    print("=" * 60)

    registered = GeneratorRegistry.list_all()
    print(f"Registered generators: {len(registered)}")
    for name in sorted(registered):
        print(f"  - {name}")

    # Check we have all expected generators
    expected = [
        "addition_single_digit",
        "addition_multi_digit",
        "subtraction_single_digit",
        "subtraction_multi_digit",
        "multiplication_single_digit",
        "multiplication_multi_digit",
        "division_single_digit",
        "division_multi_digit",
        "order_of_operations",
    ]

    for name in expected:
        assert name in registered, f"Missing generator: {name}"

    print("✓ All expected generators registered")
    print()


def test_generation():
    """Test problem generation."""
    print("=" * 60)
    print("Testing Problem Generation")
    print("=" * 60)

    generators = [
        ("addition_single_digit", 0.5),
        ("addition_multi_digit", 0.3),
        ("subtraction_single_digit", 0.5),
        ("multiplication_single_digit", 0.7),
        ("division_single_digit", 0.5),
        ("order_of_operations", 0.4),
    ]

    for name, difficulty in generators:
        gen = GeneratorRegistry.get(name)
        problem = gen.generate(difficulty=difficulty)

        print(f"\n{name} (difficulty={difficulty}):")
        print(f"  Question: {problem.question_template}")
        print(f"  Answer: {problem.answer}")
        print(f"  Steps: {len(problem.steps)}")
        for i, step in enumerate(problem.steps, 1):
            print(f"    [{i}] {step.content}")

        # Validate
        assert problem.answer, "Answer should not be empty"
        assert len(problem.steps) >= 1, "Should have at least 1 step"

    print("\n✓ All generators produce valid problems")
    print()


def test_word_spinning():
    """Test word spinning."""
    print("=" * 60)
    print("Testing Word Spinning")
    print("=" * 60)

    spinner = WordSpinner(PHRASE_BANKS)

    # Test spinning a template
    template = "{{COMPUTE_QUERY}} $7 + 5$?"

    # Generate multiple spins to see variety
    spins = set()
    for _ in range(20):
        spinner.reset_usage()  # Reset for clean variety
        result = spinner.spin(template)
        spins.add(result)

    print(f"Template: {template}")
    print(f"Unique spins generated: {len(spins)}")
    for spin in sorted(spins)[:5]:
        print(f"  - {spin}")
    if len(spins) > 5:
        print(f"  ... and {len(spins) - 5} more")

    assert len(spins) > 1, "Should generate multiple variants"

    print("\n✓ Word spinning produces variety")
    print()


def test_full_pipeline():
    """Test the complete pipeline: generate → spin → format."""
    print("=" * 60)
    print("Testing Full Pipeline")
    print("=" * 60)

    # 1. Generate
    gen = GeneratorRegistry.get("addition_multi_digit")
    problem = gen.generate(difficulty=0.3)
    print(f"\n1. Generated Problem:")
    print(f"   Template: {problem.question_template}")
    print(f"   Answer: {problem.answer}")

    # 2. Spin
    spinner = WordSpinner(PHRASE_BANKS)
    spun_question = spinner.spin(problem.question_template)

    # Create SpunProblem
    spun_steps = []
    for step in problem.steps:
        spun_content = spinner.spin(step.content)
        spun_steps.append(ReasoningStep(
            content=spun_content,
            operation=step.operation,
            justification=step.justification,
        ))

    spun_problem = SpunProblem(
        question=spun_question,
        steps=tuple(spun_steps),
        answer=problem.answer,
        original=problem,
    )

    print(f"\n2. Spun Problem:")
    print(f"   Question: {spun_problem.question}")

    # 3. Format
    formatter = ProblemFormatter()
    formatted = formatter.format(spun_problem)

    print(f"\n3. Formatted Output:")
    print("-" * 40)
    print(formatted.text)
    print("-" * 40)

    # Verify format
    assert "<|S|>" in formatted.text, "Should have scratch start token"
    assert "<|/S|>" in formatted.text, "Should have scratch end token"
    assert "<|A|>" in formatted.text, "Should have answer start token"
    assert "<|/A|>" in formatted.text, "Should have answer end token"
    assert "<|0|>" in formatted.text, "Should have first wrapped step token"
    assert "\\boxed" not in formatted.text, "Should NOT have boxed notation"

    print("\n✓ Full pipeline works correctly")
    print()


def test_formatter_step_tokens_wrap_0_to_9():
    """Formatter should use ten step tokens and wrap after <|9|>."""
    steps = tuple(ReasoningStep(content=f"$s_{i}$") for i in range(12))
    problem = Problem(
        question_template="Trace wrap?",
        steps=steps,
        answer="done",
        stage=1,
        domain=Domain.ARITHMETIC,
        problem_type="step_token_wrap",
        difficulty=1.0,
    )
    spun = SpunProblem(
        question="Trace wrap?",
        steps=steps,
        answer="done",
        original=problem,
    )

    formatted = ProblemFormatter().format(spun)
    marker_lines = [
        line.split(" ", 1)[0]
        for line in formatted.text.splitlines()
        if line.startswith("<|") and line[2:3].isdigit()
    ]

    assert marker_lines == [
        "<|0|>",
        "<|1|>",
        "<|2|>",
        "<|3|>",
        "<|4|>",
        "<|5|>",
        "<|6|>",
        "<|7|>",
        "<|8|>",
        "<|9|>",
        "<|0|>",
        "<|1|>",
    ]


def test_stage_generators():
    """Test generators for each stage."""
    print("=" * 60)
    print("Testing Stage Coverage")
    print("=" * 60)

    stage_1 = GeneratorRegistry.for_stage(1)
    stage_2 = GeneratorRegistry.for_stage(2)

    print(f"\nStage 1 generators: {len(stage_1)}")
    for gen in stage_1:
        print(f"  - {gen.__class__.__name__}: {gen.problem_types}")

    print(f"\nStage 2 generators: {len(stage_2)}")
    for gen in stage_2:
        print(f"  - {gen.__class__.__name__}: {gen.problem_types}")

    assert len(stage_1) >= 1, "Stage 1 should have registered generators"
    assert len(stage_2) >= 1, "Stage 2 should have registered generators"
    assert any(
        gen.__class__.__name__ == "FormatOnlyGenerator" for gen in stage_1
    ), "Stage 1 should include format-only generators"
    assert any(
        gen.__class__.__name__ == "OrderOfOperationsGenerator" for gen in stage_2
    ), "Stage 2 should include order-of-operations generators"

    print("\n✓ Stage coverage is adequate")
    print()


def main():
    """Run all tests."""
    print("\n" + "=" * 60)
    print("OLYMPIAD DATA LIBRARY - PIPELINE TEST")
    print("=" * 60 + "\n")

    try:
        test_registry()
        test_generation()
        test_word_spinning()
        test_full_pipeline()
        test_stage_generators()

        print("=" * 60)
        print("ALL TESTS PASSED ✓")
        print("=" * 60)
        return 0
    except Exception as e:
        print(f"\n❌ TEST FAILED: {e}")
        import traceback
        traceback.print_exc()
        return 1


if __name__ == "__main__":
    sys.exit(main())
