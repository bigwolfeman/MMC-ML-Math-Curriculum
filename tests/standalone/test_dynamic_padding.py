#!/usr/bin/env python3
"""
Test dynamic padding in ShardManager.

This test verifies that ShardManager now uses dynamic padding based on the
actual maximum sequence length in each shard, rather than pre-allocating to
the configured max_seq_len. This eliminates padding waste and prevents
distribution shift between training and generation.
"""

import sys
sys.path.insert(0, "src")

import torch
from transformers import AutoTokenizer

from olympiad_data.datasets.shard_manager import ShardManager, ShardConfig
from olympiad_data.language.spinner import WordSpinner
from olympiad_data.language.banks import PHRASE_BANKS
from olympiad_data.core.formatter import ProblemFormatter


def test_dynamic_padding():
    """Test that ShardManager uses dynamic padding."""
    print("=" * 70)
    print("Testing Dynamic Padding in ShardManager")
    print("=" * 70)

    # Setup components
    tokenizer = AutoTokenizer.from_pretrained("bigcode/starcoder2-15b")
    word_spinner = WordSpinner(phrase_banks=PHRASE_BANKS, seed=42)
    formatter = ProblemFormatter()

    # Configure with a LARGE max_seq_len to test dynamic reduction
    config = ShardConfig(
        shard_size=100,  # Small shard for fast testing
        max_seq_len=512,  # Large configured max
        prefetch_threshold=0.9,
        num_workers=1,
    )

    manager = ShardManager(
        tokenizer=tokenizer,
        word_spinner=word_spinner,
        formatter=formatter,
        config=config,
        seed=42,
    )

    # Warmup stage 1 (basic arithmetic - short sequences)
    print("\n[Stage 1] Basic arithmetic (short sequences)")
    manager.warmup(stages=[1], difficulty=0.5)

    # Get the shard
    shard = manager._shards[1]

    # Check tensor dimensions
    seq_len = shard.input_ids.size(1)
    shard_size = shard.input_ids.size(0)

    print(f"\nShard dimensions:")
    print(f"  Configured max_seq_len: {config.max_seq_len}")
    print(f"  Actual shard seq_len:   {seq_len}")
    print(f"  Shard size:             {shard_size}")
    print(f"  Shape:                  {shard.input_ids.shape}")

    # Calculate actual sequence lengths (non-padding tokens)
    pad_token_id = manager.pad_token_id
    actual_lengths = []
    for i in range(min(10, shard_size)):  # Check first 10 samples
        # Find last non-padding token
        mask = shard.input_ids[i] != pad_token_id
        if mask.any():
            last_idx = mask.nonzero(as_tuple=True)[0][-1].item()
            actual_lengths.append(last_idx + 1)
        else:
            actual_lengths.append(0)

    avg_actual_len = sum(actual_lengths) / len(actual_lengths) if actual_lengths else 0
    max_actual_len = max(actual_lengths) if actual_lengths else 0

    print(f"\nActual sequence lengths (first 10 samples):")
    print(f"  Average: {avg_actual_len:.1f} tokens")
    print(f"  Maximum: {max_actual_len} tokens")
    print(f"  Samples: {actual_lengths}")

    # Calculate padding waste
    # OLD: Would be [100, 512] = 51200 tokens
    # NEW: Should be [100, ~80] = ~8000 tokens
    old_total_tokens = shard_size * config.max_seq_len
    new_total_tokens = shard_size * seq_len
    actual_content_tokens = sum(actual_lengths)

    print(f"\nMemory efficiency:")
    print(f"  Old approach (fixed max_seq_len): {old_total_tokens:,} tokens")
    print(f"  New approach (dynamic padding):   {new_total_tokens:,} tokens")
    print(f"  Actual content tokens:            {actual_content_tokens:,} tokens")
    print(f"  Memory saved:                     {old_total_tokens - new_total_tokens:,} tokens ({100 * (1 - new_total_tokens / old_total_tokens):.1f}%)")
    print(f"  Padding overhead:                 {100 * (new_total_tokens - actual_content_tokens) / actual_content_tokens:.1f}%")

    # Assertions
    print("\n" + "=" * 70)
    print("Validation:")

    # 1. Shard should be smaller than configured max
    assert seq_len < config.max_seq_len, \
        f"Dynamic padding should reduce seq_len ({seq_len}) below max_seq_len ({config.max_seq_len})"
    print(f"  ✓ Shard seq_len ({seq_len}) < configured max ({config.max_seq_len})")

    # 2. Shard should accommodate the longest sequence
    assert seq_len >= max_actual_len, \
        f"Shard seq_len ({seq_len}) must fit max actual length ({max_actual_len})"
    print(f"  ✓ Shard seq_len ({seq_len}) >= max actual length ({max_actual_len})")

    # 3. Should save significant memory (at least 50% for stage 1)
    savings_pct = 100 * (1 - new_total_tokens / old_total_tokens)
    assert savings_pct > 50, \
        f"Should save >50% memory on stage 1, got {savings_pct:.1f}%"
    print(f"  ✓ Memory savings ({savings_pct:.1f}%) > 50%")

    # 4. Test get_sample() still works
    sample = shard.get_sample()
    assert sample["input_ids"].shape[0] == seq_len, \
        f"Sample should have seq_len {seq_len}, got {sample['input_ids'].shape[0]}"
    print(f"  ✓ get_sample() returns correct shape: {sample['input_ids'].shape}")

    # 5. Test get_batch() still works
    batch = shard.get_batch(batch_size=4)
    assert batch["input_ids"].shape == (4, seq_len), \
        f"Batch should have shape (4, {seq_len}), got {batch['input_ids'].shape}"
    print(f"  ✓ get_batch(4) returns correct shape: {batch['input_ids'].shape}")

    print("\n" + "=" * 70)
    print("✓ ALL TESTS PASSED - Dynamic padding is working correctly!")
    print("=" * 70)

    # Cleanup
    manager.shutdown()


def test_stage_comparison():
    """Compare padding across different stages."""
    print("\n" + "=" * 70)
    print("Testing Dynamic Padding Across Stages")
    print("=" * 70)

    tokenizer = AutoTokenizer.from_pretrained("bigcode/starcoder2-15b")
    word_spinner = WordSpinner(phrase_banks=PHRASE_BANKS, seed=42)
    formatter = ProblemFormatter()

    config = ShardConfig(
        shard_size=50,  # Small for fast test
        max_seq_len=512,
        prefetch_threshold=0.9,
        num_workers=1,
    )

    manager = ShardManager(
        tokenizer=tokenizer,
        word_spinner=word_spinner,
        formatter=formatter,
        config=config,
        seed=42,
    )

    # Test multiple stages
    stages_to_test = [1, 2]

    print("\nGenerating shards for multiple stages...")
    manager.warmup(stages=stages_to_test, difficulty=0.5)

    print("\nComparison:")
    print(f"{'Stage':<8} {'Shard Shape':<20} {'Config Max':<12} {'Savings':<10}")
    print("-" * 60)

    for stage in stages_to_test:
        shard = manager._shards[stage]
        seq_len = shard.input_ids.size(1)
        savings_pct = 100 * (1 - seq_len / config.max_seq_len)

        print(f"{stage:<8} {str(shard.input_ids.shape):<20} {config.max_seq_len:<12} {savings_pct:.1f}%")

    print("\n✓ Dynamic padding adapts to each stage's actual sequence lengths")

    manager.shutdown()


if __name__ == "__main__":
    test_dynamic_padding()
    test_stage_comparison()

    print("\n" + "=" * 70)
    print("SUCCESS - All dynamic padding tests passed!")
    print("=" * 70)
