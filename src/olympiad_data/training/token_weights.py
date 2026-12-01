#!/usr/bin/env python3
"""
Token Weighting for Olympiad-AI Training
=========================================

Per-token loss weighting to address the issue where structural tokens
(formatting tags) dominate the loss while being nearly 100% predictable.

The model "cheats" by nailing structure while ignoring hard content (digits).
This module provides weights to prioritize learning content tokens over
formatting tokens.

Weight Mapping:
    - Digits (0-9): 2.0 (core content)
    - Operators (+,-,*,/,=): 1.5 (important)
    - <|endoftext|>: 3.0 (must learn to stop)
    - Structural tags (<|S|>, <|/S|>, etc.): 0.3 (easy structure)
    - Step markers (<|1|>, <|2|>, <|3|>): 0.3 (easy structure)
    - Pipe |: 0.5 (formatting)
    - Newline, comma: 0.5 (formatting)
    - Other: 1.0 (default)

Record formats: the default is the tag record (``<|S|>``/``<|A|>`` structure
tags, ``<|k|>`` step markers). With a bound think_boxed ``record_format``
(``core.record_format``) the structure category is the configured record
tokens (``<think>``, ``</think>``, ``<tool_call>``, ``</tool_call>``) and there
are no step markers. This weighter is ID-based: it cannot see the
``\\boxed{}`` answer span (that is ``AnswerTokenWeighter(answer_span=
"offsets")``), and the trainer refuses it on tool-channel rows.

Example:
    >>> from transformers import AutoTokenizer
    >>> tokenizer = AutoTokenizer.from_pretrained("bigcode/starcoder2-15b")
    >>> weighter = TokenWeighter(tokenizer)
    >>> weights = weighter.get_weights_for_ids(token_ids)
    >>> # Apply to loss: weighted_loss = (loss_per_token * weights).mean()
"""

import torch
from typing import Any, Dict, List, Optional, Set, Tuple


class TokenWeighter:
    """
    Assigns per-token weights for loss computation.

    This class builds a weight tensor mapping each token_id to a weight value,
    allowing different token types to contribute differently to the loss.

    Args:
        tokenizer: HuggingFace tokenizer with encode/decode methods
        digit_weight: Weight for digit tokens (0-9)
        operator_weight: Weight for operator tokens (+,-,*,/,=,<,>,^)
        eos_weight: Weight for end-of-text token
        structure_weight: Weight for structural tags (<|S|>, <|/S|>, etc.)
        step_marker_weight: Weight for step markers (<|1|>, <|2|>, <|3|>)
        pipe_weight: Weight for pipe character |
        formatting_weight: Weight for newlines, commas
        default_weight: Weight for all other tokens
        record_format: a bound think_boxed ``RecordFormat``, or None (tags)

    Attributes:
        weight_tensor: Pre-computed tensor [vocab_size] mapping token_id -> weight
        token_categories: Dict mapping category name to set of token_ids
    """

    def __init__(
        self,
        tokenizer,
        digit_weight: float = 2.0,
        operator_weight: float = 1.5,
        eos_weight: float = 3.0,
        structure_weight: float = 0.3,
        step_marker_weight: float = 0.3,
        pipe_weight: float = 0.5,
        formatting_weight: float = 0.5,
        default_weight: float = 1.0,
        record_format: Optional[Any] = None,
    ):
        self.tokenizer = tokenizer
        self.vocab_size = len(tokenizer)
        self.record_format = record_format

        # Store weight values
        self.digit_weight = digit_weight
        self.operator_weight = operator_weight
        self.eos_weight = eos_weight
        self.structure_weight = structure_weight
        self.step_marker_weight = step_marker_weight
        self.pipe_weight = pipe_weight
        self.formatting_weight = formatting_weight
        self.default_weight = default_weight

        # Build token categories and weight tensor
        self.token_categories: Dict[str, Set[int]] = {}
        self.weight_tensor = self._build_weight_tensor()

    def _get_token_ids_for_strings(self, strings: List[str]) -> Set[int]:
        """
        Get token IDs for a list of strings.

        Tries multiple encoding strategies:
        1. Direct encode of the string
        2. Encode with space prefix (some tokenizers need this)
        3. Get from vocab dict directly

        Returns:
            Set of token IDs that encode to any of the input strings
        """
        token_ids = set()

        for s in strings:
            # Strategy 1: Direct encode
            ids = self.tokenizer.encode(s, add_special_tokens=False)
            if len(ids) == 1:
                token_ids.add(ids[0])
            elif len(ids) > 1:
                # Multi-token, try each
                for id_ in ids:
                    decoded = self.tokenizer.decode([id_])
                    if decoded.strip() == s or decoded == s:
                        token_ids.add(id_)

            # Strategy 2: Check vocab dict directly
            vocab = getattr(self.tokenizer, 'vocab', None)
            if vocab is None:
                vocab = getattr(self.tokenizer, 'get_vocab', lambda: {})()

            if s in vocab:
                token_ids.add(vocab[s])

            # Also check with common prefixes/variations
            for variant in [s, f" {s}", f"{s} ", f" {s} "]:
                if variant in vocab:
                    # Only add if it decodes back to original
                    tid = vocab[variant]
                    decoded = self.tokenizer.decode([tid]).strip()
                    if decoded == s:
                        token_ids.add(tid)

        return token_ids

    def _get_special_token_ids(self, token_names: List[str]) -> Set[int]:
        """
        Get token IDs for special tokens by name.

        Special tokens like <|S|>, <|endoftext|> may be added via
        add_special_tokens and stored differently.

        Args:
            token_names: List of special token strings

        Returns:
            Set of token IDs for the special tokens
        """
        token_ids = set()

        for name in token_names:
            # Check if in vocab directly
            vocab = getattr(self.tokenizer, 'get_vocab', lambda: {})()
            if name in vocab:
                token_ids.add(vocab[name])
                continue

            # Try encoding (some special tokens encode to single ID)
            ids = self.tokenizer.encode(name, add_special_tokens=False)
            if len(ids) == 1:
                decoded = self.tokenizer.decode([ids[0]])
                if name in decoded:
                    token_ids.add(ids[0])

            # Check additional_special_tokens
            additional = getattr(self.tokenizer, 'additional_special_tokens', [])
            if name in additional:
                idx = additional.index(name)
                additional_ids = getattr(self.tokenizer, 'additional_special_tokens_ids', [])
                if idx < len(additional_ids):
                    token_ids.add(additional_ids[idx])

        return token_ids

    def _build_weight_tensor(self) -> torch.Tensor:
        """
        Build the weight tensor mapping token_id -> weight.

        Returns:
            Tensor of shape [vocab_size] with weight for each token
        """
        # Start with default weights
        weights = torch.full((self.vocab_size,), self.default_weight)

        # 1. Digits (0-9)
        digits = [str(i) for i in range(10)]
        digit_ids = self._get_token_ids_for_strings(digits)
        self.token_categories['digits'] = digit_ids
        for tid in digit_ids:
            weights[tid] = self.digit_weight

        # 2. Operators
        operators = ['+', '-', '*', '/', '=', '<', '>', '^', '(', ')', '[', ']']
        operator_ids = self._get_token_ids_for_strings(operators)
        self.token_categories['operators'] = operator_ids
        for tid in operator_ids:
            weights[tid] = self.operator_weight

        # 3. End-of-text token
        eos_ids = set()
        if hasattr(self.tokenizer, 'eos_token_id') and self.tokenizer.eos_token_id is not None:
            eos_ids.add(self.tokenizer.eos_token_id)
        # Also check for <|endoftext|> specifically
        eos_special = self._get_special_token_ids(['<|endoftext|>'])
        eos_ids.update(eos_special)
        self.token_categories['eos'] = eos_ids
        for tid in eos_ids:
            weights[tid] = self.eos_weight

        # 4. Structural tags
        # Note: Some tags like <|Q|> and <|/Q|> might not be in the tokenizer's
        # special tokens if they weren't explicitly added. We try to find them anyway.
        if self.record_format is not None:
            # think_boxed: the configured record tokens, each one id (the
            # tokenizer builder checked that); \boxed{} is plain text.
            structure_ids = {
                self._single_id(token) for token in self.record_format.special_tokens
            }
        else:
            structure_tags = [
                '<|S|>', '<|/S|>',  # Scratchpad
                '<|A|>', '<|/A|>',  # Answer
                '<|Q|>', '<|/Q|>',  # Question
            ]
            structure_ids = self._get_special_token_ids(structure_tags)
            # Also try finding via regular encoding (for tags added via vocab)
            structure_ids.update(self._get_token_ids_for_strings(structure_tags))
        self.token_categories['structure'] = structure_ids
        for tid in structure_ids:
            weights[tid] = self.structure_weight

        # 5. Step markers (the think_boxed record numbers no step)
        step_markers = [] if self.record_format is not None else ['<|1|>', '<|2|>', '<|3|>', '<|4|>', '<|5|>']
        step_ids = self._get_special_token_ids(step_markers)
        self.token_categories['step_markers'] = step_ids
        for tid in step_ids:
            weights[tid] = self.step_marker_weight

        # 6. Pipe character
        pipe_ids = self._get_token_ids_for_strings(['|'])
        self.token_categories['pipe'] = pipe_ids
        for tid in pipe_ids:
            weights[tid] = self.pipe_weight

        # 7. Formatting (newline, comma)
        formatting = ['\n', ',', '\r', '\t']
        formatting_ids = self._get_token_ids_for_strings(formatting)
        self.token_categories['formatting'] = formatting_ids
        for tid in formatting_ids:
            weights[tid] = self.formatting_weight

        return weights

    def _single_id(self, token: str) -> int:
        """The one id a record token encodes to; raises when it is not one id."""
        ids = list(self.tokenizer.encode(token, add_special_tokens=False))
        if len(ids) != 1:
            raise ValueError(f"record token {token!r} encodes to {ids}, not one id; add it to the tokenizer first")
        return int(ids[0])

    def get_weights_for_ids(self, token_ids: torch.Tensor) -> torch.Tensor:
        """
        Get weights for a tensor of token IDs.

        Args:
            token_ids: Tensor of token IDs, any shape

        Returns:
            Tensor of same shape with weight for each token.
            Token IDs that are -100 (ignore index) or out of vocab
            get weight 0.0 (will be masked out anyway).
        """
        # Move weight tensor to same device as input
        device = token_ids.device
        if self.weight_tensor.device != device:
            self.weight_tensor = self.weight_tensor.to(device)

        # Handle ignore index (-100) and out-of-bounds
        # Create a safe index tensor (clamp to valid range)
        safe_ids = token_ids.clone()
        invalid_mask = (token_ids < 0) | (token_ids >= self.vocab_size)
        safe_ids[invalid_mask] = 0  # Use 0 as placeholder, will be masked

        # Index into weight tensor
        weights = self.weight_tensor[safe_ids]

        # Set invalid positions to 0 weight
        weights[invalid_mask] = 0.0

        return weights

    def get_category_for_token(self, token_id: int) -> str:
        """
        Get the category name for a token ID.

        Args:
            token_id: Single token ID

        Returns:
            Category name (e.g., 'digits', 'operators', 'structure', 'other')
        """
        for category, ids in self.token_categories.items():
            if token_id in ids:
                return category
        return 'other'

    def get_weight_for_token(self, token_id: int) -> float:
        """
        Get the weight for a single token ID.

        Args:
            token_id: Single token ID

        Returns:
            Weight value
        """
        if token_id < 0 or token_id >= self.vocab_size:
            return 0.0
        return self.weight_tensor[token_id].item()

    def print_weight_mapping(self, sample_tokens: Optional[List[str]] = None) -> None:
        """
        Print the weight mapping for debugging.

        Args:
            sample_tokens: Optional list of tokens to specifically check
        """
        print("\n" + "=" * 60)
        print("TokenWeighter Weight Mapping")
        print("=" * 60)

        # Print category summary
        # Map category names to weight attributes
        category_weight_map = {
            'digits': 'digit_weight',
            'operators': 'operator_weight',
            'eos': 'eos_weight',
            'structure': 'structure_weight',
            'step_markers': 'step_marker_weight',
            'pipe': 'pipe_weight',
            'formatting': 'formatting_weight',
        }
        print("\nCategory Sizes:")
        for category, ids in self.token_categories.items():
            weight_attr = category_weight_map.get(category, 'default_weight')
            weight = getattr(self, weight_attr, self.default_weight)
            print(f"  {category}: {len(ids)} tokens, weight={weight}")

        # Print sample tokens from each category
        print("\nSample Tokens per Category:")
        for category, ids in self.token_categories.items():
            if ids:
                sample_ids = list(ids)[:5]  # First 5
                samples = []
                for tid in sample_ids:
                    try:
                        decoded = self.tokenizer.decode([tid])
                        samples.append(f"'{decoded}' (id={tid})")
                    except Exception:
                        samples.append(f"(id={tid})")
                print(f"  {category}: {', '.join(samples)}")

        # Check specific tokens if provided
        if sample_tokens:
            print("\nSpecific Token Weights:")
            for token in sample_tokens:
                ids = self.tokenizer.encode(token, add_special_tokens=False)
                if len(ids) == 1:
                    tid = ids[0]
                    weight = self.get_weight_for_token(tid)
                    category = self.get_category_for_token(tid)
                    print(f"  '{token}': id={tid}, weight={weight}, category={category}")
                else:
                    print(f"  '{token}': multi-token encoding {ids}")

        print("=" * 60 + "\n")

    def __repr__(self) -> str:
        return (
            f"TokenWeighter(vocab_size={self.vocab_size}, "
            f"categories={list(self.token_categories.keys())})"
        )
