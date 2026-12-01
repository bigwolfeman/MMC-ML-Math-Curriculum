"""
Configuration for Blueberry LLM.

Source: 5-dollar-llm project
"""

from dataclasses import dataclass
from typing import Optional, Tuple


@dataclass
class BlueberryConfig:
    """
    Configuration for Blueberry minimal dense LLM.

    Default configuration is Blueberry-Nano (~88M params).

    Attributes:
        d_model: Model hidden dimension
        n_heads: Number of attention heads
        n_layers: Number of transformer layers
        d_ff: Feed-forward hidden dimension
        n_kv_heads: Number of key-value heads for GQA (< n_heads enables GQA)
        max_seq_len: Maximum sequence length
        vocab_size: Vocabulary size
        dropout: Dropout probability
    """
    # Model architecture (88M Params - Blueberry-Nano)
    d_model: int = 512
    n_heads: int = 8
    n_layers: int = 22
    d_ff: int = 2048

    # GQA parameters
    n_kv_heads: int = 4

    # Data params
    max_seq_len: int = 2048
    vocab_size: int = 49152

    # Base Training Defaults
    compile_model: bool = True
    batch_size: int = 8
    gradient_accumulation_steps: int = 1
    train_tokens: int = 8000000

    # Learning Rate (Aggressive for pre-training)
    muon_lr: float = 0.024
    muon_momentum: float = 0.95
    adamw_lr: float = 0.006
    warmup_ratio: float = 0.0
    schedule_type: str = "constant"

    # Evaluation
    eval_every: Optional[int] = None
    eval_steps: int = 100
    eval_milestones: Optional[Tuple[int, ...]] = None

    # Regularization
    weight_decay: float = 0.2
    dropout: float = 0.0
    grad_clip: float = 1.0
    use_amp: bool = True

    # Logging
    log_milestones: Tuple[int, ...] = (100, 500, 1000)

    def __post_init__(self):
        self.d_k = self.d_model // self.n_heads
        assert self.d_model % self.n_heads == 0, "d_model must be divisible by n_heads"
        # Ensure n_kv_heads <= n_heads for valid GQA
        if self.n_kv_heads > self.n_heads:
            self.n_kv_heads = max(1, self.n_heads // 2)
        assert self.n_heads % self.n_kv_heads == 0, "n_heads must be divisible by n_kv_heads"
