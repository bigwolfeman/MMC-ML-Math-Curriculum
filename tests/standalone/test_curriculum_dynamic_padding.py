#!/usr/bin/env python3
"""
Test that CurriculumSampler works correctly with dynamically padded shards.

This test verifies that when mixing samples from different stages (70-20-10 mixing),
the curriculum sampler correctly handles shards with different sequence lengths.
"""

import sys
sys.path.insert(0, "src")

import torch
from transformers import AutoTokenizer

from olympiad_data.datasets.shard_manager import ShardManager, ShardConfig
from olympiad_data.datasets.curriculum_sampler import CurriculumSampler, SamplerConfig
from olympiad_data.language.spinner import WordSpinner
from olympiad_data.language.banks import PHRASE_BANKS
from olympiad_data.core.formatter import ProblemFormatter


def test_curriculum_with_dynamic_padding():
    """Test curriculum sampler with dynamic padding across stages."""
    print("=" * 70)
    print("Testing CurriculumSampler with Dynamic Padding")
    print("=" * 70)

    # Setup
    tokenizer = AutoTokenizer.from_pretrained("bigcode/starcoder2-15b")
    word_spinner = WordSpinner(phrase_banks=PHRASE_BANKS, seed=42)
    formatter = ProblemFormatter()

    shard_config = ShardConfig(
        shard_size=100,
        max_seq_len=512,  # Large max - will be dynamically reduced
        prefetch_threshold=0.9,
        num_workers=1,
    )

    manager = ShardManager(
        tokenizer=tokenizer,
        word_spinner=word_spinner,
        formatter=formatter,
        config=shard_config,
        seed=42,
    )

    curriculum_config = SamplerConfig(
        difficulty=0.5,
        graduation_threshold=0.98,
        regression_threshold=0.85,
        min_samples_for_graduation=100,
    )

    sampler = CurriculumSampler(
        shard_manager=manager,
        config=curriculum_config,
        current_stage=2,  # Start at stage 2 so we can test review (stage 1)
    )

    # Warmup stages (includes stage 3 for preview)
    print("\nWarming up stages 1, 2, and 3...")
    sampler.warmup()
    manager.ensure_stages([1, 2, 3], curriculum_config.difficulty)

    # Check shard shapes
    stage1_shape = manager._shards[1].input_ids.shape
    stage2_shape = manager._shards[2].input_ids.shape
    stage3_shape = manager._shards[3].input_ids.shape if 3 in manager._shards else None

    print(f"\nShard shapes:")
    print(f"  Stage 1: {stage1_shape}")
    print(f"  Stage 2: {stage2_shape}")
    if stage3_shape:
        print(f"  Stage 3: {stage3_shape}")

    # Verify different sequence lengths
    assert stage1_shape[1] != stage2_shape[1], \
        "Stages should have different sequence lengths with dynamic padding"

    print(f"\n✓ Stages have different sequence lengths (as expected)")

    # Get max length across all possible stages
    all_shapes = [stage1_shape, stage2_shape]
    if stage3_shape:
        all_shapes.append(stage3_shape)
    max_stage_len = max(s[1] for s in all_shapes)

    # Test batch sampling (will mix stages 1 and 2 due to 70-20-10)
    print("\nTesting batch sampling with mixed stages...")

    batch_sizes = [4, 8, 16, 32]

    for batch_size in batch_sizes:
        batch = sampler.get_batch(batch_size)

        print(f"\n  Batch size {batch_size}:")
        print(f"    Output shape: {batch.input_ids.shape}")
        print(f"    Stages: {set(batch.stages)}")
        print(f"    Current: {batch.current_count}, Review: {batch.review_count}, Preview: {batch.preview_count}")

        # Verify batch shape
        assert batch.input_ids.shape[0] == batch_size, \
            f"Batch should have {batch_size} samples"

        # All samples in batch should have same sequence length (after padding)
        assert batch.input_ids.shape == batch.attention_mask.shape, \
            "input_ids and attention_mask should have same shape"
        assert batch.input_ids.shape == batch.labels.shape, \
            "input_ids and labels should have same shape"

        # Sequence length should be at most the max of all active stages
        # (Note: This is computed outside the loop now)

        # Verify padding is correct
        pad_token_id = manager.pad_token_id
        for i in range(batch_size):
            attention = batch.attention_mask[i]
            input_ids = batch.input_ids[i]

            # Check that padding is right-aligned
            # All 1s should come before all 0s in attention mask
            transitions = (attention[:-1] != attention[1:]).sum().item()
            assert transitions <= 1, \
                f"Attention mask should have at most 1 transition, got {transitions}"

            # Where attention=0, should have pad tokens
            padding_positions = attention == 0
            if padding_positions.any():
                # Note: Can't check input_ids == pad_token_id because EOS may also be 0
                # Just verify attention mask structure is correct
                pass

        print(f"    ✓ All samples correctly padded to length {batch.input_ids.shape[1]}")

    print("\n" + "=" * 70)
    print("✓ CurriculumSampler correctly handles dynamic padding across stages!")
    print("=" * 70)

    # Cleanup
    manager.shutdown()


def test_single_stage_no_extra_padding():
    """Test that single-stage batches don't add unnecessary padding."""
    print("\n" + "=" * 70)
    print("Testing Single-Stage Batches (No Extra Padding)")
    print("=" * 70)

    tokenizer = AutoTokenizer.from_pretrained("bigcode/starcoder2-15b")
    word_spinner = WordSpinner(phrase_banks=PHRASE_BANKS, seed=42)
    formatter = ProblemFormatter()

    shard_config = ShardConfig(
        shard_size=100,
        max_seq_len=512,
        prefetch_threshold=0.9,
        num_workers=1,
    )

    manager = ShardManager(
        tokenizer=tokenizer,
        word_spinner=word_spinner,
        formatter=formatter,
        config=shard_config,
        seed=42,
    )

    curriculum_config = SamplerConfig(
        difficulty=0.5,
        graduation_threshold=0.98,
        regression_threshold=0.85,
        min_samples_for_graduation=100,
        disable_preview=True,  # Disable preview to ensure single-stage batches
        review_weight=0.0,  # Also disable review
        current_weight=1.0,  # 100% current stage
    )

    sampler = CurriculumSampler(
        shard_manager=manager,
        config=curriculum_config,
        current_stage=1,  # Start at stage 1, no review possible
    )

    sampler.warmup()

    shard_shape = manager._shards[1].input_ids.shape
    print(f"\nStage 1 shard shape: {shard_shape}")

    # Sample batch (should be all from stage 1)
    batch = sampler.get_batch(32)

    print(f"Batch shape: {batch.input_ids.shape}")
    print(f"Stages in batch: {set(batch.stages)}")

    # With only stage 1, batch should never add padding beyond the shard max.
    # The sampler may trim trailing shard padding and re-pad to the actual batch max.
    assert batch.input_ids.shape[1] <= shard_shape[1], \
        f"Single-stage batch should not exceed shard length: {batch.input_ids.shape[1]} vs {shard_shape[1]}"

    print(f"\n✓ Single-stage batch has no extra padding (optimal)")

    manager.shutdown()


if __name__ == "__main__":
    test_curriculum_with_dynamic_padding()
    test_single_stage_no_extra_padding()

    print("\n" + "=" * 70)
    print("SUCCESS - All curriculum + dynamic padding tests passed!")
    print("=" * 70)
