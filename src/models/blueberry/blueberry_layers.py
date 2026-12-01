"""
Layers for Blueberry LLM.

Includes:
    - Rotary: RoPE positional embeddings wrapper
    - MultiHeadAttention: GQA-capable attention
    - TransformerBlock: Standard transformer block with Squared ReLU FFN

Source: 5-dollar-llm project
"""

from typing import Optional, Tuple

import torch
import torch.nn as nn
import torch.nn.functional as F

from .blueberry_components import SquaredReLUFeedForward

# RMSNorm handles mixed-precision dtype correctly
from ..norms import RMSNorm

# Try to import torchtune RoPE, provide fallback
_TORCHTUNE_AVAILABLE = False
try:
    from torchtune.modules import RotaryPositionalEmbeddings
    _TORCHTUNE_AVAILABLE = True
except ImportError:
    RotaryPositionalEmbeddings = None


class Rotary(nn.Module):
    """
    Rotary Positional Embeddings wrapper.

    Uses torchtune's RoPE implementation if available, otherwise falls
    back to a simple implementation.

    PERFORMANCE: Pre-computes position indices to avoid torch.arange() per call.

    Args:
        dim: Per-head dimension
        max_seq_len: Maximum sequence length
    """

    def __init__(self, dim: int, max_seq_len: int):
        super().__init__()
        self.dim = dim
        self.max_seq_len = max_seq_len

        if _TORCHTUNE_AVAILABLE and RotaryPositionalEmbeddings is not None:
            self.rope = RotaryPositionalEmbeddings(
                dim=dim, max_seq_len=max_seq_len, base=10000
            )
            self._use_torchtune = True
            # PERF: Pre-compute position indices to avoid arange() per call
            self.register_buffer(
                'position_ids',
                torch.arange(max_seq_len),
                persistent=False
            )
        else:
            # Fallback: precompute frequencies
            self._use_torchtune = False
            inv_freq = 1.0 / (10000 ** (torch.arange(0, dim, 2).float() / dim))
            t = torch.arange(max_seq_len)
            freqs = torch.outer(t, inv_freq)
            emb = torch.cat((freqs, freqs), dim=-1)
            self.register_buffer('cos_cached', emb.cos().unsqueeze(0).unsqueeze(2), persistent=False)  # [1, T, 1, D]
            self.register_buffer('sin_cached', emb.sin().unsqueeze(0).unsqueeze(2), persistent=False)

    def _rotate_half(self, x):
        """Rotates half the hidden dims of the input."""
        x1 = x[..., : x.shape[-1] // 2]
        x2 = x[..., x.shape[-1] // 2 :]
        return torch.cat((-x2, x1), dim=-1)

    def forward(self, x_BTHD: torch.Tensor, position_offset: int = 0):
        """
        Apply rotary positional embeddings.

        Args:
            x_BTHD: Input tensor [B, T, H, D]
            position_offset: Starting position for RoPE (for incremental generation)

        Returns:
            Tensor with RoPE applied [B, T, H, D]
        """
        seq_len = x_BTHD.shape[1]

        if self._use_torchtune:
            # PERF: Use pre-computed position indices instead of torch.arange() per call
            # This avoids GPU memory allocation overhead in hot path
            input_pos = self.position_ids[position_offset:position_offset + seq_len]
            return self.rope(x_BTHD, input_pos=input_pos)
        else:
            # Fallback implementation with offset
            cos = self.cos_cached[:, position_offset:position_offset + seq_len]
            sin = self.sin_cached[:, position_offset:position_offset + seq_len]
            return (x_BTHD * cos) + (self._rotate_half(x_BTHD) * sin)


class MultiHeadAttention(nn.Module):
    """
    Multi-Head Attention with Grouped Query Attention (GQA) support.

    Uses RoPE for positional encoding and supports GQA when n_kv_heads < n_heads.

    Args:
        d_model: Model hidden dimension
        n_heads: Number of query heads
        max_seq_len: Maximum sequence length
        dropout: Dropout probability
        n_kv_heads: Number of key/value heads (enables GQA if < n_heads)
    """

    def __init__(
        self,
        d_model: int,
        n_heads: int,
        max_seq_len: int,
        dropout: float = 0.1,
        n_kv_heads: int | None = None,
    ):
        super().__init__()
        self.d_model = d_model
        self.n_heads = n_heads
        self.n_kv_heads = n_kv_heads if n_kv_heads is not None else n_heads
        self.num_key_value_groups = self.n_heads // self.n_kv_heads
        self.d_k = d_model // n_heads

        self.q_proj = nn.Linear(d_model, d_model, bias=False)
        self.k_proj = nn.Linear(d_model, self.n_kv_heads * self.d_k, bias=False)
        self.v_proj = nn.Linear(d_model, self.n_kv_heads * self.d_k, bias=False)
        self.w_o = nn.Linear(d_model, d_model, bias=False)
        self.q_norm = RMSNorm(self.d_k)
        self.k_norm = RMSNorm(self.d_k)
        self.rotary = Rotary(self.d_k, max_seq_len)
        self.dropout = dropout

    def forward(
        self,
        x: torch.Tensor,
        past_kv: Optional[Tuple[torch.Tensor, torch.Tensor]] = None,
        use_cache: bool = False,
    ) -> Tuple[torch.Tensor, Optional[Tuple[torch.Tensor, torch.Tensor]]]:
        """
        Forward pass with optional KV caching.

        Args:
            x: Input tensor [B, T, D]
            past_kv: Optional tuple of (past_K, past_V) each [B, H, past_T, D]
            use_cache: Whether to return updated KV cache

        Returns:
            output: Attention output [B, T, D]
            new_kv: Updated KV cache if use_cache=True, else None
        """
        batch_size, seq_len = x.size(0), x.size(1)

        # Calculate position offset from past cache
        position_offset = 0
        if past_kv is not None:
            position_offset = past_kv[0].shape[2]  # past_T dimension

        # Calculate queries, keys, and values
        Q = self.q_proj(x).reshape(
            batch_size, seq_len, self.n_heads, self.d_k
        )  # [B, T, H, D]
        K = self.k_proj(x).reshape(
            batch_size, seq_len, self.n_kv_heads, self.d_k
        )  # [B, T, KV_H, D]
        V = self.v_proj(x).reshape(
            batch_size, seq_len, self.n_kv_heads, self.d_k
        )  # [B, T, KV_H, D]

        # Apply RoPE with position offset for incremental generation
        Q = self.rotary(self.q_norm(Q), position_offset=position_offset)
        K = self.rotary(self.k_norm(K), position_offset=position_offset)

        # Transpose to [B, H, T, D] for attention
        K = K.transpose(1, 2)  # [B, KV_H, T, D]
        V = V.transpose(1, 2)  # [B, KV_H, T, D]

        # Concatenate with past KV cache if provided
        if past_kv is not None:
            K = torch.cat([past_kv[0], K], dim=2)  # [B, KV_H, past_T + T, D]
            V = torch.cat([past_kv[1], V], dim=2)  # [B, KV_H, past_T + T, D]

        # Store cache before expanding for GQA
        new_kv = (K, V) if use_cache else None

        # PERF: Expand K/V for GQA using view + expand (no memory copy)
        # Instead of repeat_interleave which allocates new memory, we reshape
        # to add a group dimension and expand it, creating a view.
        # [B, KV_H, T, D] -> [B, KV_H, 1, T, D] -> [B, KV_H, G, T, D] -> [B, H, T, D]
        if self.n_kv_heads != self.n_heads:
            batch_size = K.shape[0]
            kv_seq_len = K.shape[2]
            # Reshape to [B, KV_H, 1, T, D] and expand to [B, KV_H, G, T, D]
            K = K.unsqueeze(2).expand(
                batch_size, self.n_kv_heads, self.num_key_value_groups, kv_seq_len, self.d_k
            ).reshape(batch_size, self.n_heads, kv_seq_len, self.d_k)
            V = V.unsqueeze(2).expand(
                batch_size, self.n_kv_heads, self.num_key_value_groups, kv_seq_len, self.d_k
            ).reshape(batch_size, self.n_heads, kv_seq_len, self.d_k)

        Q = Q.transpose(1, 2)  # [B, H, T, D]

        # Use causal attention only for full sequence, not incremental
        is_causal = past_kv is None and seq_len > 1

        attn_output = F.scaled_dot_product_attention(
            Q, K, V, is_causal=is_causal, dropout_p=self.dropout if self.training else 0.0
        )
        attn_output = attn_output.transpose(1, 2).reshape(
            batch_size, seq_len, self.d_model
        )
        return self.w_o(attn_output), new_kv


class TransformerBlock(nn.Module):
    """
    Standard transformer block with Squared ReLU feed-forward.

    Uses pre-norm architecture with RMSNorm.

    Args:
        d_model: Model hidden dimension
        n_heads: Number of attention heads
        d_ff: Feed-forward hidden dimension
        max_seq_len: Maximum sequence length
        dropout: Dropout probability
        n_kv_heads: Number of key/value heads for GQA
    """

    def __init__(
        self,
        d_model: int,
        n_heads: int,
        d_ff: int,
        max_seq_len: int,
        dropout: float = 0.1,
        n_kv_heads: int | None = None,
    ):
        super().__init__()

        self.attention = MultiHeadAttention(d_model, n_heads, max_seq_len, dropout, n_kv_heads)
        self.feed_forward = SquaredReLUFeedForward(d_model, d_ff, dropout)

        # Normalization layers (RMSNorm handles mixed-precision dtype correctly)
        self.norm1 = RMSNorm(d_model)
        self.norm2 = RMSNorm(d_model)
        self.dropout = nn.Dropout(dropout)

    def forward(
        self,
        x: torch.Tensor,
        past_kv: Optional[Tuple[torch.Tensor, torch.Tensor]] = None,
        use_cache: bool = False,
    ) -> Tuple[torch.Tensor, Optional[Tuple[torch.Tensor, torch.Tensor]]]:
        """
        Forward pass with optional KV caching.

        Args:
            x: Input tensor [B, T, D]
            past_kv: Optional KV cache from previous forward
            use_cache: Whether to return updated KV cache

        Returns:
            output: Block output [B, T, D]
            new_kv: Updated KV cache if use_cache=True, else None
        """
        # Self-attention with KV cache
        attn_out, new_kv = self.attention(self.norm1(x), past_kv=past_kv, use_cache=use_cache)
        x = x + self.dropout(attn_out)

        # Feed-forward
        ff_out = self.feed_forward(self.norm2(x))
        x = x + self.dropout(ff_out)
        return x, new_kv
