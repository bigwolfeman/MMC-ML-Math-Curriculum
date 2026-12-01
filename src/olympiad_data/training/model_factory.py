#!/usr/bin/env python3
"""
Model Factory for Olympiad-AI
==============================

Model-agnostic parameter counting and config-summary utilities shared
across the training and profiling paths.

Provides:
    - count_parameters: Utility for parameter counting
    - count_parameters_by_module: Per-module parameter breakdown
    - verify_model_config: Config/parameter summary for any OlympiadModel
    - print_model_summary: Pretty-print that summary

Example:
    >>> from olympiad_data.training.model_factory import count_parameters
    >>> print(f"Model params: {count_parameters(model):,}")
"""

from dataclasses import dataclass
from typing import Dict, Any

import torch.nn as nn


@dataclass
class OlympiadModelConfig:
    """
    Configuration for ~120M parameter Olympiad-AI model.

    This configuration is optimized for math reasoning with:
    - 768 hidden dimension for good representational capacity
    - 12 attention heads for multi-headed attention
    - 12 layers for sufficient depth
    - Windowed attention for efficient long sequences
    - No neural memory initially (can be enabled later)
    """

    # Core architecture
    vocab_size: int = 49169       # StarCoder2 base (49152) + 17 special tokens
    effective_vocab_size: int = 100  # Start small, grow with curriculum
    d_model: int = 768
    n_heads: int = 12             # 768/12 = 64 per head
    n_layers: int = 12
    d_ff: int = 3072              # 4x expansion

    # Attention
    max_seq_len: int = 2048
    window_size: int = 512
    n_persistent: int = 16        # Global context tokens
    use_block_sparse: bool = True
    block_size: int = 64
    causal: bool = True

    # Position encoding
    rope_base: float = 10000.0

    # Regularization
    dropout: float = 0.0
    attention_dropout: float = 0.0

    # Embedding
    tie_weights: bool = True

    # Neural Memory (DISABLED for initial training)
    use_neural_memory: bool = False


def count_parameters(model: nn.Module, non_embedding: bool = False) -> int:
    """
    Count trainable parameters in a model.

    Args:
        model: PyTorch model
        non_embedding: If True, try to exclude embedding parameters

    Returns:
        Number of trainable parameters
    """
    if non_embedding and hasattr(model, 'get_num_params'):
        return model.get_num_params(non_embedding=True)

    return sum(p.numel() for p in model.parameters() if p.requires_grad)


def count_parameters_by_module(model: nn.Module) -> Dict[str, int]:
    """
    Count parameters broken down by top-level module.

    Args:
        model: PyTorch model

    Returns:
        Dictionary mapping module names to parameter counts
    """
    counts = {}
    for name, module in model.named_children():
        count = sum(p.numel() for p in module.parameters())
        counts[name] = count
    return counts


def verify_model_config(model) -> Dict[str, Any]:
    """
    Verify model configuration and return summary.
    Works with any model that follows the OlympiadModel protocol.

    Args:
        model: Model to verify (TitanMAC, HRM, Blueberry, etc.)

    Returns:
        Dictionary with configuration summary
    """
    # Calculate parameter counts
    total_params = count_parameters(model, non_embedding=False)
    non_embed_params = count_parameters(model, non_embedding=True)

    # Get basic info from OlympiadModel protocol
    hidden_size = getattr(model, 'hidden_size', None)
    vocab_size = getattr(model, 'vocab_size', None)

    # Try to get TitanMAC-style config for detailed info
    config = getattr(model, 'config', None)
    if config is not None and hasattr(config, 'd_model'):
        # TitanMAC-style config with full details
        d_model = config.d_model
        d_ff = getattr(config, 'd_ff', d_model * 4)
        if hasattr(config, 'n_layers'):
            n_layers = config.n_layers
        elif all(hasattr(config, name) for name in ('n_prelude', 'n_core', 'n_coda')):
            n_layers = config.n_prelude + config.n_core + config.n_coda
        else:
            n_layers = 12
        n_heads = getattr(config, 'n_heads', 12)
        max_seq_len = getattr(config, 'max_seq_len', 2048)
        window_size = getattr(config, 'window_size', 512)
        n_persistent = getattr(config, 'n_persistent', 0)
        tie_weights = getattr(config, 'tie_weights', True)
        use_neural_memory = getattr(config, 'use_neural_memory', False)

        # Calculate expected parameter count
        per_layer = 4 * d_model ** 2 + 2 * d_model * d_ff
        layer_params = per_layer * n_layers
        embed_params = vocab_size * d_model if vocab_size else 0
        if not tie_weights:
            embed_params *= 2
        persistent_params = n_persistent * d_model if n_persistent > 0 else 0

        return {
            "model_type": type(model).__name__,
            "config": {
                "vocab_size": vocab_size,
                "d_model": d_model,
                "n_heads": n_heads,
                "n_layers": n_layers,
                "d_ff": d_ff,
                "max_seq_len": max_seq_len,
                "window_size": window_size,
                "n_persistent": n_persistent,
                "tie_weights": tie_weights,
                "use_neural_memory": use_neural_memory,
            },
            "parameters": {
                "total": total_params,
                "non_embedding": non_embed_params,
                "embedding_estimate": embed_params,
                "layer_estimate": layer_params,
                "persistent_estimate": persistent_params,
            },
            "memory_estimate_mb": total_params * 4 / 1e6,
            "memory_estimate_bf16_mb": total_params * 2 / 1e6,
        }
    else:
        # Generic model - use OlympiadModel protocol properties
        return {
            "model_type": type(model).__name__,
            "config": {
                "vocab_size": vocab_size,
                "hidden_size": hidden_size,
            },
            "parameters": {
                "total": total_params,
                "non_embedding": non_embed_params,
            },
            "memory_estimate_mb": total_params * 4 / 1e6,
            "memory_estimate_bf16_mb": total_params * 2 / 1e6,
        }


def print_model_summary(model) -> None:
    """
    Print a summary of the model configuration and parameters.
    Works with any model that follows the OlympiadModel protocol.

    Args:
        model: Model (TitanMAC, HRM, Blueberry, etc.)
    """
    summary = verify_model_config(model)
    model_type = summary.get("model_type", "Unknown")

    print("\n" + "=" * 60)
    print(f"{model_type} Model Summary")
    print("=" * 60)

    print("\nConfiguration:")
    for key, value in summary["config"].items():
        if value is not None:
            print(f"  {key}: {value}")

    print("\nParameters:")
    for key, value in summary["parameters"].items():
        if isinstance(value, (int, float)):
            print(f"  {key}: {value:,}")
        else:
            print(f"  {key}: {value}")

    print(f"\nMemory Estimate:")
    print(f"  FP32: {summary['memory_estimate_mb']:.1f} MB")
    print(f"  BF16: {summary['memory_estimate_bf16_mb']:.1f} MB")

    print("\nModule breakdown:")
    for name, count in count_parameters_by_module(model).items():
        print(f"  {name}: {count:,}")

    print("=" * 60 + "\n")
