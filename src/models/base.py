"""
Base Protocol for Olympiad-AI trainable models.

This module defines the OlympiadModel Protocol that any model architecture
must implement to be trainable with the Olympiad curriculum system.

The protocol ensures:
    1. Standard forward pass with optional labels for loss computation
    2. Hidden state access for the trainer's loss path
    3. Property access for model introspection (hidden_size, vocab_size)

Example:
    >>> from models import OlympiadModel, ModelRegistry
    >>> model = ModelRegistry.create("morph_seed", vocab_size=50000, d_model=512)
    >>> # Model conforms to OlympiadModel protocol
    >>> output = model.forward(input_ids, labels=labels)
    >>> logits = output["logits"]
"""

from typing import Protocol, Dict, Any, Tuple, Optional, runtime_checkable
import torch


@runtime_checkable
class OlympiadModel(Protocol):
    """
    Interface for models trainable on Olympiad curriculum.

    Any model implementing this protocol can be used with:
        - TeacherForcingTrainer for the weighted-NLL training step
        - CurriculumSampler for 70-20-10 mixing
        - MaskedTokenizer for progressive vocabulary expansion

    Required Methods:
        forward: Standard forward pass
        forward_with_hidden_states: Forward pass returning hidden states
        parameters: Model parameters for optimizer
        train: Set training mode
        eval: Set evaluation mode
        to: Move to device

    Required Properties:
        hidden_size: Hidden dimension (d_model)
        vocab_size: Vocabulary size for tokenizer coordination
    """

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
            attention_mask: Attention mask [B, T] (optional)
            labels: Target token IDs for loss computation [B, T] (optional)
            **kwargs: Additional model-specific arguments

        Returns:
            Dict containing:
                - "logits": [B, T, vocab_size] output logits
                - "loss": scalar (if labels provided)
                - Additional model-specific outputs
        """
        ...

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
            attention_mask: Attention mask [B, T] (optional)
            labels: Target token IDs for loss computation [B, T] (optional)

        Returns:
            output: Dict with "logits" [B, T, V] and optionally "loss"
            hidden_states: [B, T, hidden_size] hidden states
        """
        ...

    @property
    def hidden_size(self) -> int:
        """
        Hidden dimension of the model.

        Returns:
            int: The hidden dimension (d_model) of the model
        """
        ...

    @property
    def vocab_size(self) -> int:
        """
        Vocabulary size.

        Returns:
            int: The vocabulary size the model was initialized with
        """
        ...

    def parameters(self):
        """
        Model parameters for optimizer.

        Returns:
            Iterator over model parameters
        """
        ...

    def train(self, mode: bool = True):
        """
        Set training mode.

        Args:
            mode: If True, set to training mode; if False, set to eval mode
        """
        ...

    def eval(self):
        """Set evaluation mode."""
        ...

    def to(self, device):
        """
        Move model to device.

        Args:
            device: Target device (e.g., "cuda", "cpu", torch.device)

        Returns:
            Self for chaining
        """
        ...


def apply_vocab_mask(logits: torch.Tensor, vocab_mask: Optional[torch.Tensor]) -> torch.Tensor:
    """Restrict next-token logits ``[..., V]`` to an allowed vocabulary.

    Two mask forms exist, and every generator goes through this one function:
    a bool mask (True = allowed), which every producer returns
    (``get_vocab_mask`` of the masked, compact and shard tokenizers), and a
    float additive mask (0 = allowed, -inf = blocked). Adding a bool mask to
    float logits adds 1.0 to the allowed ids and blocks nothing, which is what
    the five generators did until 2026-09-30 (found by Spec 03 S3-TR).
    """
    if vocab_mask is None:
        return logits
    if vocab_mask.dtype == torch.bool:
        return logits.masked_fill(~vocab_mask, float("-inf"))
    if vocab_mask.is_floating_point():
        return logits + vocab_mask
    raise TypeError(f"vocab_mask must be bool (True = allowed) or float (0 / -inf), got {vocab_mask.dtype}")
