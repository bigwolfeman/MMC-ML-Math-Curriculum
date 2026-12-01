"""
Collation functions for batching training samples.

This module provides collate functions for use with PyTorch DataLoader.
These functions handle:
- Padding sequences to uniform length
- Proper label masking for padded positions
- Batching metadata

Example:
    >>> from torch.utils.data import DataLoader
    >>> from olympiad_data.datasets import SyntheticMathDataset, math_collate_fn
    >>>
    >>> dataset = SyntheticMathDataset(...)
    >>> loader = DataLoader(
    ...     dataset,
    ...     batch_size=32,
    ...     collate_fn=math_collate_fn,
    ... )
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import Any, Dict, List, Optional, Union

import torch


__all__ = [
    "math_collate_fn",
    "create_collate_fn",
    "BatchedSamples",
]


@dataclass
class BatchedSamples:
    """
    A batch of tokenized samples.

    Attributes:
        input_ids: Batched token IDs [batch_size, seq_len]
        attention_mask: Batched attention mask [batch_size, seq_len]
        labels: Batched labels with -100 for ignored positions [batch_size, seq_len]
        stages: List of curriculum stages for each sample
        problem_types: List of problem types for each sample
    """
    input_ids: torch.Tensor
    attention_mask: torch.Tensor
    labels: torch.Tensor
    stages: List[int]
    problem_types: List[str]

    def to(self, device: Union[str, torch.device]) -> "BatchedSamples":
        """Move batch to device."""
        return BatchedSamples(
            input_ids=self.input_ids.to(device),
            attention_mask=self.attention_mask.to(device),
            labels=self.labels.to(device),
            stages=self.stages,
            problem_types=self.problem_types,
        )


def math_collate_fn(
    batch: List[Dict[str, Any]],
    pad_token_id: int = 0,
    label_pad_id: int = -100,
    max_length: Optional[int] = None,
    padding_side: str = "right",
) -> Dict[str, torch.Tensor]:
    """
    Collate function for math training batches.

    Pads all sequences in the batch to the same length and creates
    proper attention masks and label masks.

    Args:
        batch: List of sample dictionaries from SyntheticMathDataset
        pad_token_id: Token ID to use for padding (default 0)
        label_pad_id: Value to use for label padding (default -100)
        max_length: Optional maximum length (truncates if exceeded)
        padding_side: Where to add padding ("right" or "left")

    Returns:
        Dictionary containing:
        - input_ids: [batch_size, max_seq_len]
        - attention_mask: [batch_size, max_seq_len]
        - labels: [batch_size, max_seq_len] with -100 for masked positions
        - stages: List of stage numbers
        - problem_types: List of problem type strings

    Example:
        >>> batch = [sample1, sample2, sample3]
        >>> collated = math_collate_fn(batch)
        >>> collated["input_ids"].shape
        torch.Size([3, max_seq_len])
    """
    if not batch:
        raise ValueError("Empty batch provided to collate function")

    # Extract sequences and metadata
    input_ids_list = [sample["input_ids"] for sample in batch]
    attention_masks = [sample["attention_mask"] for sample in batch]
    labels_list = [sample["labels"] for sample in batch]
    stages = [sample.get("stage", 1) for sample in batch]
    problem_types = [sample.get("problem_type", "unknown") for sample in batch]

    # Find max length in batch
    batch_max_len = max(len(ids) for ids in input_ids_list)

    # Apply max_length constraint if specified
    if max_length is not None:
        batch_max_len = min(batch_max_len, max_length)

    # Pad sequences
    padded_input_ids = []
    padded_attention_masks = []
    padded_labels = []

    for input_ids, attention_mask, labels in zip(
        input_ids_list, attention_masks, labels_list
    ):
        # Convert to list if tensor
        if isinstance(input_ids, torch.Tensor):
            input_ids = input_ids.tolist()
        if isinstance(attention_mask, torch.Tensor):
            attention_mask = attention_mask.tolist()
        if isinstance(labels, torch.Tensor):
            labels = labels.tolist()

        # Truncate if needed
        if len(input_ids) > batch_max_len:
            input_ids = input_ids[:batch_max_len]
            attention_mask = attention_mask[:batch_max_len]
            labels = labels[:batch_max_len]

        # Calculate padding needed
        pad_len = batch_max_len - len(input_ids)

        if pad_len > 0:
            if padding_side == "right":
                # Pad on right
                input_ids = input_ids + [pad_token_id] * pad_len
                attention_mask = attention_mask + [0] * pad_len
                labels = labels + [label_pad_id] * pad_len
            else:
                # Pad on left
                input_ids = [pad_token_id] * pad_len + input_ids
                attention_mask = [0] * pad_len + attention_mask
                labels = [label_pad_id] * pad_len + labels

        padded_input_ids.append(input_ids)
        padded_attention_masks.append(attention_mask)
        padded_labels.append(labels)

    # Convert to tensors
    return {
        "input_ids": torch.tensor(padded_input_ids, dtype=torch.long),
        "attention_mask": torch.tensor(padded_attention_masks, dtype=torch.long),
        "labels": torch.tensor(padded_labels, dtype=torch.long),
        "stages": stages,
        "problem_types": problem_types,
    }


def create_collate_fn(
    pad_token_id: int = 0,
    label_pad_id: int = -100,
    max_length: Optional[int] = None,
    padding_side: str = "right",
    return_dataclass: bool = False,
):
    """
    Factory function to create a customized collate function.

    Args:
        pad_token_id: Token ID to use for padding
        label_pad_id: Value to use for label padding (-100)
        max_length: Optional maximum sequence length
        padding_side: Where to add padding ("right" or "left")
        return_dataclass: If True, return BatchedSamples instead of dict

    Returns:
        Collate function with the specified configuration

    Example:
        >>> collate_fn = create_collate_fn(
        ...     pad_token_id=tokenizer.pad_token_id,
        ...     max_length=512,
        ... )
        >>> loader = DataLoader(dataset, collate_fn=collate_fn)
    """
    def collate_fn(batch: List[Dict[str, Any]]) -> Union[Dict[str, Any], BatchedSamples]:
        result = math_collate_fn(
            batch,
            pad_token_id=pad_token_id,
            label_pad_id=label_pad_id,
            max_length=max_length,
            padding_side=padding_side,
        )

        if return_dataclass:
            return BatchedSamples(
                input_ids=result["input_ids"],
                attention_mask=result["attention_mask"],
                labels=result["labels"],
                stages=result["stages"],
                problem_types=result["problem_types"],
            )

        return result

    return collate_fn


def pad_sequence_custom(
    sequences: List[torch.Tensor],
    padding_value: int = 0,
    padding_side: str = "right",
    max_length: Optional[int] = None,
) -> torch.Tensor:
    """
    Pad a list of sequences to the same length.

    Args:
        sequences: List of 1D tensors to pad
        padding_value: Value to use for padding
        padding_side: "right" or "left"
        max_length: Optional maximum length (truncates if exceeded)

    Returns:
        Stacked tensor of shape [batch_size, max_seq_len]
    """
    # Get max length
    batch_max_len = max(len(seq) for seq in sequences)
    if max_length is not None:
        batch_max_len = min(batch_max_len, max_length)

    # Pad each sequence
    padded = []
    for seq in sequences:
        # Truncate if needed
        if len(seq) > batch_max_len:
            seq = seq[:batch_max_len]

        pad_len = batch_max_len - len(seq)

        if pad_len > 0:
            padding = torch.full((pad_len,), padding_value, dtype=seq.dtype)
            if padding_side == "right":
                seq = torch.cat([seq, padding])
            else:
                seq = torch.cat([padding, seq])

        padded.append(seq)

    return torch.stack(padded)
