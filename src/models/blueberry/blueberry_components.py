"""
Components for Blueberry LLM.

Includes:
    - SquaredReLUFeedForward: Primer-style squared ReLU FFN

Source: 5-dollar-llm project
"""

import torch
import torch.nn as nn
import torch.nn.functional as F
from typing import Tuple, Optional


class SquaredReLUFeedForward(nn.Module):
    """
    Squared ReLU FeedForward layer (Primer-style).

    Uses (max(0, x))^2 as the activation function, which has been
    shown to improve training efficiency in some settings.

    Args:
        d_model: Input/output dimension
        d_ff: Hidden dimension
        dropout: Dropout probability
    """

    def __init__(self, d_model: int, d_ff: int, dropout: float = 0.1):
        super().__init__()
        self.up_proj = nn.Linear(d_model, d_ff, bias=False)
        self.down_proj = nn.Linear(d_ff, d_model, bias=False)
        self.dropout = nn.Dropout(dropout)

    def forward(self, x):
        # Activation is (max(0, x))^2
        return self.down_proj(self.dropout(torch.square(F.relu(self.up_proj(x)))))
