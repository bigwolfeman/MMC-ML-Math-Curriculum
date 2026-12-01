"""
Blueberry wrapper and factory for Olympiad-AI model registry.

This module provides:
    1. BlueberryWrapper class that adds OlympiadModel-compliant interface
    2. Factory function registered with ModelRegistry

The wrapper adapts Blueberry's minimal LLM for curriculum training,
adding the required OlympiadModel protocol methods.

Example:
    >>> from models import ModelRegistry
    >>> model = ModelRegistry.create(
    ...     "blueberry",
    ...     vocab_size=50000,
    ...     d_model=512,
    ...     n_heads=8,
    ...     n_layers=22,
    ...     device="cuda",
    ... )
    >>> print(model.hidden_size)  # 512
    >>> print(model.vocab_size)   # 50000
"""

import sys
from pathlib import Path
from typing import Dict, Any, Optional, Tuple

import torch
import torch.nn as nn
import torch.nn.functional as F

# Ensure parent is importable
_src_dir = Path(__file__).parent.parent.parent
if str(_src_dir) not in sys.path:
    sys.path.insert(0, str(_src_dir))

from .blueberry_llm import MinimalLLM
from .blueberry_config import BlueberryConfig
from ..base import apply_vocab_mask
from ..registry import ModelRegistry


class BlueberryWrapper(nn.Module):
    """
    Wrapper around Blueberry MinimalLLM that ensures OlympiadModel protocol compliance.

    This wrapper:
        1. Adds `hidden_size` property (returns config.d_model)
        2. Adds `vocab_size` property (returns config.vocab_size)
        3. Provides forward() interface with labels support
        4. Implements forward_with_hidden_states for the trainer's loss path

    Args:
        model: The underlying MinimalLLM instance

    Attributes:
        model: The wrapped Blueberry model

    Example:
        >>> config = BlueberryConfig(vocab_size=50000, d_model=512)
        >>> base_model = MinimalLLM(config)
        >>> wrapped = BlueberryWrapper(base_model)
        >>> wrapped.hidden_size  # 512
    """

    def __init__(self, model: MinimalLLM):
        super().__init__()
        self.model = model

    @property
    def config(self) -> BlueberryConfig:
        """Access the underlying model's configuration."""
        return self.model.config

    @property
    def hidden_size(self) -> int:
        """
        Hidden dimension (d_model).

        Returns:
            d_model from the model configuration
        """
        return self.model.config.d_model

    @property
    def vocab_size(self) -> int:
        """
        Vocabulary size.

        Returns:
            vocab_size from the model configuration
        """
        return self.model.config.vocab_size

    def forward(
        self,
        input_ids: torch.Tensor,
        attention_mask: Optional[torch.Tensor] = None,
        labels: Optional[torch.Tensor] = None,
        **kwargs
    ) -> Dict[str, Any]:
        """
        Standard forward pass.

        Args:
            input_ids: Input token IDs [B, T]
            attention_mask: Attention mask [B, T] (not used, included for interface)
            labels: Target token IDs for loss computation [B, T] (optional)
            **kwargs: Additional arguments (ignored)

        Returns:
            Dict containing:
                - "logits": [B, T, vocab_size] output logits
                - "loss": scalar (if labels provided)
        """
        logits, _ = self.model(input_ids, use_cache=False)

        result = {"logits": logits}

        # Compute loss if labels provided
        if labels is not None:
            # Shift logits and labels for next-token prediction
            shift_logits = logits[:, :-1, :].contiguous()
            shift_labels = labels[:, 1:].contiguous()

            loss = F.cross_entropy(
                shift_logits.view(-1, self.vocab_size),
                shift_labels.view(-1),
                ignore_index=-100,
            )
            result["loss"] = loss

        return result

    def forward_with_hidden_states(
        self,
        input_ids: torch.Tensor,
        attention_mask: Optional[torch.Tensor] = None,
        labels: Optional[torch.Tensor] = None,
    ) -> Tuple[Dict[str, Any], torch.Tensor]:
        """
        Forward pass returning hidden states alongside the logits.

        Args:
            input_ids: Input token IDs [B, T]
            attention_mask: Attention mask [B, T] (not used)
            labels: Target token IDs for loss computation [B, T] (optional)

        Returns:
            output: Dict with "logits" [B, T, V] and optionally "loss"
            hidden_states: [B, T, d_model] hidden states
        """
        logits, hidden_states, _ = self.model.forward_with_hidden(input_ids, use_cache=False)

        result = {"logits": logits}

        # Compute loss if labels provided
        if labels is not None:
            shift_logits = logits[:, :-1, :].contiguous()
            shift_labels = labels[:, 1:].contiguous()

            loss = F.cross_entropy(
                shift_logits.view(-1, self.vocab_size),
                shift_labels.view(-1),
                ignore_index=-100,
            )
            result["loss"] = loss

        return result, hidden_states

    def generate(
        self,
        prompt_ids: torch.Tensor,
        max_new_tokens: int = 256,
        temperature: float = 0.0,
        vocab_mask: Optional[torch.Tensor] = None,
        eos_token_id: Optional[int] = None,
        use_kv_cache: bool = True,
    ) -> torch.Tensor:
        """
        KV-cached autoregressive generation.

        O(T) memory via KV cache instead of O(T^2) from reprocessing.
        Each step processes 1 token attending to cached keys.

        Args:
            prompt_ids: [B, prompt_len] input token IDs
            max_new_tokens: max tokens to generate
            temperature: 0 = greedy
            vocab_mask: [vocab_size], bool (True = allowed) or float (0 / -inf); see models.base.apply_vocab_mask
            eos_token_id: stop on this token
            use_kv_cache: must be True (kept for API compat)

        Returns:
            [B, prompt_len + generated_len] full sequence
        """
        # Prefill: process prompt, build KV cache
        logits, kv_cache = self.model(prompt_ids, use_cache=True)
        generated = prompt_ids

        # Cap so total sequence stays within RoPE buffer
        rope_limit = self.config.max_seq_len - prompt_ids.shape[1]
        actual_max = min(max_new_tokens, rope_limit)

        for _ in range(actual_max):
            next_logits = logits[:, -1, :]

            next_logits = apply_vocab_mask(next_logits, vocab_mask)

            if temperature == 0.0:
                next_token = next_logits.argmax(dim=-1, keepdim=True)
            else:
                probs = F.softmax(next_logits / temperature, dim=-1)
                next_token = torch.multinomial(probs, num_samples=1)

            generated = torch.cat([generated, next_token], dim=1)

            if eos_token_id is not None and (next_token == eos_token_id).all():
                break

            # Incremental: forward just the new token with KV cache
            logits, kv_cache = self.model(next_token, past_key_values=kv_cache, use_cache=True)

        return generated

    def get_num_params(self, non_embedding: bool = True) -> int:
        """Get number of parameters."""
        return self.model.get_num_params(non_embedding=non_embedding)

    def __repr__(self) -> str:
        return f"BlueberryWrapper(d_model={self.hidden_size}, vocab_size={self.vocab_size}, n_layers={self.config.n_layers})"


@ModelRegistry.register("blueberry")
def create_blueberry(
    vocab_size: int,
    d_model: int = 512,
    n_heads: int = 8,
    n_layers: int = 22,
    d_ff: Optional[int] = None,
    n_kv_heads: Optional[int] = None,
    max_seq_len: int = 2048,
    dropout: float = 0.0,
    device: str = "cuda",
    **kwargs,
) -> BlueberryWrapper:
    """
    Factory function for Blueberry.

    Creates a Blueberry model wrapped in BlueberryWrapper to ensure
    OlympiadModel protocol compliance.

    Args:
        vocab_size: Vocabulary size for embeddings
        d_model: Model dimension
        n_heads: Number of attention heads
        n_layers: Number of transformer layers
        d_ff: Feed-forward dimension (defaults to 4 * d_model)
        n_kv_heads: Number of key/value heads for GQA (defaults to n_heads // 2)
        max_seq_len: Maximum sequence length
        dropout: Dropout probability
        device: Target device
        **kwargs: Additional parameters (ignored)

    Returns:
        BlueberryWrapper instance moved to specified device

    Example:
        >>> from models import ModelRegistry
        >>> model = ModelRegistry.create(
        ...     "blueberry",
        ...     vocab_size=50000,
        ...     d_model=512,
        ...     n_heads=8,
        ...     n_layers=22,
        ...     device="cuda",
        ... )
    """
    # Default d_ff to 4 * d_model if not specified
    if d_ff is None:
        d_ff = d_model * 4

    # Default n_kv_heads to half of n_heads for GQA
    if n_kv_heads is None:
        n_kv_heads = max(1, n_heads // 2)

    # Build config
    config = BlueberryConfig(
        vocab_size=vocab_size,
        d_model=d_model,
        n_heads=n_heads,
        n_layers=n_layers,
        d_ff=d_ff,
        n_kv_heads=n_kv_heads,
        max_seq_len=max_seq_len,
        dropout=dropout,
    )

    # Create model
    model = MinimalLLM(config)

    # Wrap for protocol compliance
    wrapped = BlueberryWrapper(model)

    # Move to device
    return wrapped.to(device)
