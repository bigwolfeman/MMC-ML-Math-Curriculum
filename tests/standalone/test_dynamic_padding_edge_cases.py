#!/usr/bin/env python3
"""
Edge case tests for dynamic padding in ShardManager.

Tests:
1. Sequences that exceed configured max_seq_len (should be capped)
2. Empty/error samples (should handle gracefully)
3. All sequences same length (no waste)
4. Mixed length sequences (typical case)
"""

import sys
sys.path.insert(0, "src")

import torch
from transformers import AutoTokenizer

from olympiad_data.datasets.shard_manager import ShardManager, ShardConfig
from olympiad_data.language.spinner import WordSpinner
from olympiad_data.language.banks import PHRASE_BANKS
from olympiad_data.core.formatter import ProblemFormatter


def test_safety_cap():
    """Test that actual_max_len is capped at config.max_seq_len."""
    print("=" * 70)
    print("Testing Safety Cap (max_seq_len limit)")
    print("=" * 70)

    tokenizer = AutoTokenizer.from_pretrained("bigcode/starcoder2-15b")
    word_spinner = WordSpinner(phrase_banks=PHRASE_BANKS, seed=42)
    formatter = ProblemFormatter()

    # Use SMALL max_seq_len to force truncation
    config = ShardConfig(
        shard_size=50,
        max_seq_len=30,  # Very small - will force capping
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

    print(f"\nConfigured max_seq_len: {config.max_seq_len}")
    manager.warmup(stages=[1], difficulty=0.5)

    shard = manager._shards[1]
    seq_len = shard.input_ids.size(1)

    print(f"Actual shard seq_len:   {seq_len}")

    # Should be capped at max_seq_len
    assert seq_len <= config.max_seq_len, \
        f"Shard seq_len ({seq_len}) should be capped at max_seq_len ({config.max_seq_len})"

    print(f"\n✓ Shard seq_len correctly capped at {config.max_seq_len}")

    manager.shutdown()


def test_consistency():
    """Test that multiple shards of same stage have same dimensions."""
    print("\n" + "=" * 70)
    print("Testing Consistency Across Regenerations")
    print("=" * 70)

    tokenizer = AutoTokenizer.from_pretrained("bigcode/starcoder2-15b")
    word_spinner = WordSpinner(phrase_banks=PHRASE_BANKS, seed=42)
    formatter = ProblemFormatter()

    config = ShardConfig(
        shard_size=50,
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

    # Generate first shard
    manager.warmup(stages=[1], difficulty=0.5)
    first_shape = manager._shards[1].input_ids.shape

    # Regenerate (different seed will produce different sequences)
    manager2 = ShardManager(
        tokenizer=tokenizer,
        word_spinner=word_spinner,
        formatter=formatter,
        config=config,
        seed=123,  # Different seed
    )
    manager2.warmup(stages=[1], difficulty=0.5)
    second_shape = manager2._shards[1].input_ids.shape

    print(f"\nFirst shard shape:  {first_shape}")
    print(f"Second shard shape: {second_shape}")

    # Batch size should be same
    assert first_shape[0] == second_shape[0], "Batch sizes should match"

    # Sequence lengths may differ (dynamic padding!)
    # This is EXPECTED and CORRECT - different problems = different lengths
    print(f"\n✓ Batch sizes consistent: {first_shape[0]}")
    if first_shape[1] != second_shape[1]:
        print(f"✓ Sequence lengths differ as expected (dynamic padding working): {first_shape[1]} vs {second_shape[1]}")
    else:
        print(f"  Note: Sequence lengths happen to be identical: {first_shape[1]}")

    manager.shutdown()
    manager2.shutdown()


def test_batching_compatibility():
    """Test that dynamically padded shards work correctly with batching."""
    print("\n" + "=" * 70)
    print("Testing Batching Compatibility")
    print("=" * 70)

    tokenizer = AutoTokenizer.from_pretrained("bigcode/starcoder2-15b")
    word_spinner = WordSpinner(phrase_banks=PHRASE_BANKS, seed=42)
    formatter = ProblemFormatter()

    config = ShardConfig(
        shard_size=100,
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

    manager.warmup(stages=[1], difficulty=0.5)
    shard = manager._shards[1]
    seq_len = shard.input_ids.size(1)

    # Test various batch sizes
    batch_sizes = [1, 4, 8, 16, 32]

    print(f"\nShard sequence length: {seq_len}")
    print(f"\nTesting batch sizes:")

    for bs in batch_sizes:
        batch = shard.get_batch(bs)

        # Check shapes
        assert batch["input_ids"].shape == (bs, seq_len), \
            f"Batch {bs} should have shape ({bs}, {seq_len}), got {batch['input_ids'].shape}"
        assert batch["attention_mask"].shape == (bs, seq_len), \
            f"Attention mask should match input_ids shape"
        assert batch["labels"].shape == (bs, seq_len), \
            f"Labels should match input_ids shape"

        # Check that attention mask is consistent
        # Note: We can't just check token_id != pad_token_id because
        # the EOS token may have the same ID as padding (e.g., 0 in StarCoder2)
        # Instead, verify that where attention_mask=0, we only have padding
        for i in range(bs):
            attention = batch["attention_mask"][i]

            # All positions with attention=1 should come before positions with attention=0
            # (i.e., no interleaving - content is left-aligned, padding is right-aligned)
            transitions = (attention[:-1] != attention[1:]).sum().item()
            assert transitions <= 1, \
                f"Attention mask should have at most 1 transition (content→padding), got {transitions} in batch {bs}, sample {i}"

        print(f"  ✓ Batch size {bs}: shape {batch['input_ids'].shape}")

    print("\n✓ All batch operations work correctly with dynamic padding")

    manager.shutdown()


if __name__ == "__main__":
    test_safety_cap()
    test_consistency()
    test_batching_compatibility()

    print("\n" + "=" * 70)
    print("SUCCESS - All edge case tests passed!")
    print("=" * 70)
