"""
Blueberry Minimal Dense LLM.

A lightweight transformer language model with:
    - Squared ReLU feed-forward (Primer-style)
    - Grouped Query Attention (GQA)
    - RoPE positional encoding
    - Weight-tied embeddings

Source: 5-dollar-llm project
"""

import torch
import torch.nn as nn
import math
from typing import Optional, Dict, Any, List, Tuple

from .blueberry_config import BlueberryConfig
from .blueberry_layers import TransformerBlock

# RMSNorm handles mixed-precision dtype correctly
from ..norms import RMSNorm


class MinimalLLM(nn.Module):
    """
    Minimal dense LLM (Blueberry architecture).

    A streamlined transformer language model designed for efficient training
    with modern techniques like GQA and Squared ReLU.

    Args:
        config: BlueberryConfig with model parameters

    Attributes:
        config: Model configuration
        token_embedding: Token embedding layer
        transformer_blocks: List of transformer blocks (original name)
        layers: Alias for transformer_blocks (for DeepNestedOptimizer compatibility)
        norm: Final RMS normalization
        lm_head: Language modeling head (tied to embeddings)
    """

    def __init__(self, config: BlueberryConfig):
        super().__init__()
        self.config = config

        # Token embeddings
        self.token_embedding = nn.Embedding(config.vocab_size, config.d_model)
        self.position_dropout = nn.Dropout(config.dropout)

        # Transformer blocks
        self.transformer_blocks = nn.ModuleList(
            [
                TransformerBlock(
                    config.d_model,
                    config.n_heads,
                    config.d_ff,
                    config.max_seq_len,
                    config.dropout,
                    n_kv_heads=config.n_kv_heads,
                )
                for i in range(config.n_layers)
            ]
        )
        # Alias for DeepNestedOptimizer compatibility (expects 'layers' attribute)
        self.layers = self.transformer_blocks

        # Output layers (RMSNorm handles mixed-precision dtype correctly)
        self.norm = RMSNorm(config.d_model)
        self.output_dropout = nn.Dropout(config.dropout)

        # Language modeling head (tied with embeddings)
        self.lm_head = nn.Linear(config.d_model, config.vocab_size, bias=False)
        self.lm_head.weight = self.token_embedding.weight

        self.apply(self._init_weights)

    def _init_weights(self, module):
        """Initialize weights using normal distribution."""
        if isinstance(module, nn.Linear):
            torch.nn.init.normal_(module.weight, mean=0.0, std=0.02)
            if module.bias is not None:
                torch.nn.init.zeros_(module.bias)
        elif isinstance(module, nn.Embedding):
            torch.nn.init.normal_(module.weight, mean=0.0, std=0.02)

    def forward(
        self,
        x: torch.Tensor,
        past_key_values: Optional[List[Tuple[torch.Tensor, torch.Tensor]]] = None,
        use_cache: bool = False,
    ) -> Tuple[torch.Tensor, Optional[List[Tuple[torch.Tensor, torch.Tensor]]]]:
        """
        Forward pass with optional KV caching.

        Args:
            x: Input token IDs [B, T]
            past_key_values: Optional list of KV caches, one per layer
            use_cache: Whether to return updated KV caches

        Returns:
            logits: [B, T, vocab_size]
            new_past_key_values: Updated KV caches if use_cache=True
        """
        # Token embeddings
        x = self.token_embedding(x) * math.sqrt(self.config.d_model)
        x = self.position_dropout(x)

        # Pass through transformer blocks with KV caching
        new_past_key_values = [] if use_cache else None
        for i, block in enumerate(self.layers):
            past_kv = past_key_values[i] if past_key_values is not None else None
            x, new_kv = block(x, past_kv=past_kv, use_cache=use_cache)
            if use_cache:
                new_past_key_values.append(new_kv)

        # Output projection
        x = self.norm(x)
        x = self.output_dropout(x)
        logits = self.lm_head(x)

        return logits, new_past_key_values

    def forward_with_hidden(
        self,
        x: torch.Tensor,
        past_key_values: Optional[List[Tuple[torch.Tensor, torch.Tensor]]] = None,
        use_cache: bool = False,
    ) -> Tuple[torch.Tensor, torch.Tensor, Optional[List[Tuple[torch.Tensor, torch.Tensor]]]]:
        """
        Forward pass returning hidden states with optional KV caching.

        Args:
            x: Input token IDs [B, T]
            past_key_values: Optional list of KV caches, one per layer
            use_cache: Whether to return updated KV caches

        Returns:
            logits: [B, T, vocab_size]
            hidden_states: [B, T, d_model] final hidden states before lm_head
            new_past_key_values: Updated KV caches if use_cache=True
        """
        # Token embeddings
        x = self.token_embedding(x) * math.sqrt(self.config.d_model)
        x = self.position_dropout(x)

        # Pass through transformer blocks with KV caching
        new_past_key_values = [] if use_cache else None
        for i, block in enumerate(self.layers):
            past_kv = past_key_values[i] if past_key_values is not None else None
            x, new_kv = block(x, past_kv=past_kv, use_cache=use_cache)
            if use_cache:
                new_past_key_values.append(new_kv)

        # Output normalization (hidden states)
        hidden_states = self.norm(x)
        x = self.output_dropout(hidden_states)
        logits = self.lm_head(x)

        return logits, hidden_states, new_past_key_values

    def get_num_params(self, non_embedding: bool = True) -> int:
        """
        Get number of parameters.

        Args:
            non_embedding: If True, exclude embedding parameters

        Returns:
            Number of parameters
        """
        n_params = sum(p.numel() for p in self.parameters())
        if non_embedding:
            n_params -= self.token_embedding.weight.numel()
        return n_params
