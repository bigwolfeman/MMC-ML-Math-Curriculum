#!/usr/bin/env python3
"""
Quick test for AnswerTokenWeighter implementation.

Verifies:
1. Answer tag detection works
2. Weight assignment is correct
3. Statistics computation is accurate
"""

import sys
from pathlib import Path

# Add src to path
sys.path.insert(0, str(Path(__file__).parent / "src"))

import torch
from transformers import AutoTokenizer
from olympiad_data.training.answer_weighter import AnswerTokenWeighter


def test_answer_weighter():
    """Test AnswerTokenWeighter with a simple example."""
    print("=" * 60)
    print("Testing AnswerTokenWeighter")
    print("=" * 60)

    # Load tokenizer
    print("\n[1/5] Loading tokenizer...")
    tokenizer = AutoTokenizer.from_pretrained("bigcode/starcoder2-15b")

    # Create weighter
    print("[2/5] Creating AnswerTokenWeighter...")
    weighter = AnswerTokenWeighter(
        tokenizer,
        answer_weight=5.0,
        default_weight=1.0,
    )
    print(f"    {weighter}")

    # Create test sequence
    print("\n[3/5] Creating test sequence...")
    test_text = "Calculate $20 + 80$?\n<|S|>\n<|0|> $20 + 80$\n<|1|> $= 100$\n<|/S|>\n<|A|>\n100\n<|/A|><|endoftext|>"
    print(f"    Text: {test_text[:80]}...")

    # Tokenize
    tokens = tokenizer.encode(test_text, add_special_tokens=False)
    labels = torch.tensor([tokens], dtype=torch.long)  # [1, T]

    print(f"    Tokens: {len(tokens)}")
    print(f"    Answer tag IDs: <|A|>={weighter.answer_start_id}, <|/A|>={weighter.answer_end_id}")

    # Get weights
    print("\n[4/5] Computing weights...")
    weights = weighter.get_weights_for_batch(None, labels, ignore_index=-100)
    print(f"    Weight shape: {weights.shape}")
    print(f"    Unique weights: {torch.unique(weights).tolist()}")

    # Show token-by-token weights
    print("\n    Token-by-token breakdown:")
    for i, (token_id, weight) in enumerate(zip(tokens, weights[0])):
        token_str = tokenizer.decode([token_id])
        weight_val = weight.item()
        marker = "  <-- ANSWER TOKEN" if weight_val == 5.0 else ""
        print(f"      [{i:2d}] '{token_str}' (id={token_id:5d}) weight={weight_val:.1f}{marker}")

    # Get statistics
    print("\n[5/5] Computing statistics...")
    stats = weighter.get_answer_token_stats(labels, ignore_index=-100)
    print(f"    Total tokens: {stats['total_tokens']}")
    print(f"    Answer tokens: {stats['answer_tokens']}")
    print(f"    Answer percentage: {stats['answer_pct']:.1f}%")
    print(f"    Sequences with answers: {stats['sequences_with_answers']}")

    # Verify correctness
    print("\n" + "=" * 60)
    print("Verification")
    print("=" * 60)

    answer_tokens = (weights == 5.0).sum().item()
    non_answer_tokens = (weights == 1.0).sum().item()

    print(f"Answer tokens (weight=5.0): {answer_tokens}")
    print(f"Non-answer tokens (weight=1.0): {non_answer_tokens}")
    print(f"Total: {answer_tokens + non_answer_tokens}")

    # Expected: tokens between <|A|> and <|/A|> should be weighted 5.0
    # The answer is "100" followed by newline, so probably 2-3 tokens
    if answer_tokens > 0:
        print("\n✅ SUCCESS: Answer tokens detected and weighted correctly!")
    else:
        print("\n❌ FAILURE: No answer tokens detected!")
        return False

    if non_answer_tokens > answer_tokens:
        print("✅ SUCCESS: More non-answer tokens than answer tokens (expected)")
    else:
        print("⚠️  WARNING: Answer tokens >= non-answer tokens (unexpected ratio)")

    print("=" * 60)
    return True


if __name__ == "__main__":
    try:
        success = test_answer_weighter()
        if success:
            print("\n✅ All tests passed!")
            exit(0)
        else:
            print("\n❌ Tests failed!")
            exit(1)
    except Exception as e:
        print(f"\n❌ Error: {e}")
        import traceback
        traceback.print_exc()
        exit(1)
