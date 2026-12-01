#!/usr/bin/env python3
"""
Answer Token Weighting for Olympiad-AI Training
===============================================

Context-aware token weighting that heavily prioritizes tokens inside
answer tags (<|A|>...<|/A|>) over format and scratchpad tokens.

The Problem:
    - Sequences have ~30 tokens total
    - ~27 tokens are format/scratchpad (easy to learn)
    - ~2-3 tokens are the actual answer (hard to compute)
    - Standard cross-entropy treats them equally
    - Loss drops to 0 from format tokens while answer is still wrong

The Solution:
    - Weight answer tokens 5-10x higher than everything else
    - Forces optimizer to prioritize getting the answer right
    - Prevents "false convergence" where loss=0 but accuracy=0%

Example:
    >>> from transformers import AutoTokenizer
    >>> tokenizer = AutoTokenizer.from_pretrained("bigcode/starcoder2-15b")
    >>> weighter = AnswerTokenWeighter(tokenizer, answer_weight=5.0)
    >>> weights = weighter.get_weights_for_batch(input_ids, labels)
    >>> # Apply to loss: weighted_loss = (loss_per_token * weights).sum() / weights.sum()
"""

import torch
from typing import Optional

ANSWER_START_TOKEN = '<|A|>'
ANSWER_END_TOKEN = '<|/A|>'

# Spec 03 R-7 (maintainer 2026-09-30, amends Spec 02 C-08): the answer content of
# a tool-channel record (the <tool_response> content) is upweighted like a DSL
# answer. `tool_answer_weight=None` means "the same as answer_weight"; the
# trainer key `tool_answer_weight` overrides it.

# Where the answer span comes from:
#   tags    - between the <|A|> and <|/A|> ids in the labels (the <|S|>/<|A|>
#             record formats)
#   offsets - a per-token bool `answer_mask` built at tokenization from the
#             character span of the boxed answer (think_boxed record format,
#             core/record_format.py); no tag ids exist in that vocabulary
ANSWER_SPAN_MODES = ("tags", "offsets")


class AnswerTokenWeighter:
    """
    Assigns context-aware per-token weights for loss computation.

    Tokens inside <|A|>...<|/A|> tags get higher weight than all other tokens.
    This aligns the loss function with the evaluation metric (answer correctness).

    Args:
        tokenizer: HuggingFace tokenizer with encode/decode methods
        answer_weight: Weight multiplier for tokens inside <|A|>...<|/A|>
        default_weight: Weight for all other tokens
        tool_answer_weight: answer-content weight of a tool-channel row
            (trainer key ``tool_answer_weight``); None (default) uses
            ``answer_weight`` (Spec 03 R-7)
        answer_span: ``tags`` (default) or ``offsets``; ``offsets`` reads the
            span from the ``answer_mask`` argument and never touches the
            tokenizer (the think_boxed vocabulary has no <|A|> token)

    Attributes:
        answer_start_id: Token ID for <|A|> tag
        answer_end_id: Token ID for <|/A|> tag
        answer_weight: Multiplier for answer tokens
        default_weight: Weight for non-answer tokens
    """

    def __init__(
        self,
        tokenizer,
        answer_weight: float = 5.0,
        default_weight: float = 1.0,
        tool_answer_weight: Optional[float] = None,
        answer_span: str = "tags",
    ):
        if answer_span not in ANSWER_SPAN_MODES:
            raise ValueError(f"answer_span must be one of {ANSWER_SPAN_MODES}, got {answer_span!r}")
        self.tokenizer = tokenizer
        self.answer_weight = answer_weight
        self.default_weight = default_weight
        self.tool_answer_weight = answer_weight if tool_answer_weight is None else tool_answer_weight
        self.answer_span = answer_span

        self.answer_start_id = None
        self.answer_end_id = None
        if answer_span == "offsets":
            return
        self._load_answer_token_ids()

        missing_tokens = []
        if self.answer_start_id is None:
            missing_tokens.append(ANSWER_START_TOKEN)
        if self.answer_end_id is None:
            missing_tokens.append(ANSWER_END_TOKEN)

        if missing_tokens and hasattr(tokenizer, "add_special_tokens"):
            tokenizer.add_special_tokens({"additional_special_tokens": missing_tokens})
            self._load_answer_token_ids()

        if self.answer_start_id is None or self.answer_end_id is None:
            raise ValueError(
                f"Could not find answer tags in tokenizer vocab. "
                f"Found: <|A|>={self.answer_start_id}, <|/A|>={self.answer_end_id}"
            )

    def _load_answer_token_ids(self) -> None:
        """Load answer tag token IDs after any tokenizer special-token registration."""
        vocab = self.tokenizer.get_vocab()
        self.answer_start_id = vocab.get(ANSWER_START_TOKEN)
        self.answer_end_id = vocab.get(ANSWER_END_TOKEN)

    def answer_region(self, labels: torch.Tensor) -> torch.Tensor:
        """Bool [B, T]: positions strictly inside a closed <|A|>...<|/A|> span."""
        if self.answer_span == "offsets":
            raise ValueError(
                "answer_span='offsets' has no answer tag ids; pass answer_mask "
                "(the think_boxed records' per-token answer span)"
            )
        # Identify start/end tag positions across entire batch at once [B, T]
        is_start = (labels == self.answer_start_id)
        is_end = (labels == self.answer_end_id)

        # Cumsum trick: positions where we've seen more starts than ends
        # are inside an answer region.
        #   seq:  ... <|A|> 3 5 <|/A|> ... <|A|> 7 <|/A|> ...
        #   start_cs: 0 1 1 1 1   1   1   2  2  2   2
        #   end_cs:   0 0 0 0 1   1   1   1  1  2   2
        #   inside:   F T T T F   F   F   T  T  F   F
        #   ~start:   T F T T T   T   T   F  T  T   T
        #   answer:   F F T T F   F   F   F  T  F   F  (excludes tags)
        start_cumsum = is_start.cumsum(dim=1)
        end_int = is_end.to(torch.int32)  # computed once, reused below
        end_cumsum = end_int.cumsum(dim=1)

        # Only count regions that have a closing tag (reverse cumsum checks
        # if there's at least one end tag at or after each position)
        has_end_after = end_int.flip(dims=[1]).cumsum(dim=1).flip(dims=[1]) > 0
        return (start_cumsum > end_cumsum) & ~is_start & has_end_after

    def get_weights_for_batch(
        self,
        input_ids: torch.Tensor,
        labels: torch.Tensor,
        ignore_index: int = -100,
        tool_rows: Optional[torch.Tensor] = None,
        answer_mask: Optional[torch.Tensor] = None,
    ) -> torch.Tensor:
        """
        Get per-token weights for a batch, identifying answer regions.

        Fully vectorized — no Python loops, no GPU→CPU synchronization.
        Uses cumulative sum to identify tokens between <|A|> and <|/A|> tags.

        Args:
            input_ids: Input token IDs [B, T] (for context, can be None)
            labels: Label token IDs [B, T] (used to identify answer tags)
            ignore_index: Label value to ignore (positions with this get 0 weight)
            tool_rows: Optional bool [B], True for a tool-channel row (Spec 02
                §7.2). A tool row's answer content weighs
                ``tool_answer_weight`` instead of ``answer_weight``; every other position of
                every row weighs exactly what it does without this argument.
                None (tool variants off) takes the original code path.
            answer_mask: bool [B, T] aligned with ``labels``: the answer
                content positions (``answer_span='offsets'``, required there,
                and refused under ``tags``).

        Returns:
            Tensor [B, T] with weight for each position
        """
        inside_answer = self._inside(labels, answer_mask)

        # Build weights via arithmetic instead of torch.where over two freshly
        # allocated scalar tensors. Creating `torch.tensor(weight, device=cuda)`
        # per call is a synchronous host->device allocation that dominated this
        # function (~2.6ms/call eager -> ~69us with this form, bit-identical:
        # answer_weight/default_weight are exactly representable in fp32, so
        # `inside*(aw-dw)+dw` reproduces the where() result exactly). In-place
        # mul_/add_ avoids further temporaries.
        weights = inside_answer.to(torch.float)
        if tool_rows is None:
            weights.mul_(self.answer_weight - self.default_weight).add_(self.default_weight)
        else:
            # Per-row answer weight, same arithmetic form: a [B, 1] factor
            # instead of a scalar. Both factors are exactly representable in
            # fp32, so DSL rows are bit-identical to the scalar path. The two
            # branches are Python scalars (wrapped numbers), so no weight
            # tensor is built on the host and copied per call.
            row_scale = torch.where(
                tool_rows.to(device=labels.device, dtype=torch.bool),
                self.tool_answer_weight - self.default_weight,
                self.answer_weight - self.default_weight,
            ).to(weights.dtype)
            weights.mul_(row_scale.unsqueeze(1)).add_(self.default_weight)

        # Zero out ignored positions
        weights.masked_fill_(labels == ignore_index, 0.0)

        return weights

    def get_answer_token_stats(
        self,
        labels: torch.Tensor,
        ignore_index: int = -100,
        weights: torch.Tensor = None,
        tool_rows: Optional[torch.Tensor] = None,
        answer_mask: Optional[torch.Tensor] = None,
    ) -> dict:
        """
        Get statistics about answer tokens in a batch.

        Args:
            labels: Label token IDs [B, T]
            ignore_index: Label value to ignore
            weights: Pre-computed weights from get_weights_for_batch (avoids recomputation)
            tool_rows: bool [B] when the batch mixes channels. A tool row's
                answer tokens weigh 1.0 like its other tokens, so they cannot
                be found from the weights; the span mask is recomputed.

        Returns:
            Dict with:
                - total_tokens: Total supervised tokens
                - answer_tokens: Tokens inside <|A|>...<|/A|>
                - answer_pct: Percentage of tokens that are answers
                - sequences_with_answers: Number of sequences containing answers
        """
        valid_mask = (labels != ignore_index)
        if answer_mask is not None or self.answer_span == "offsets":
            is_answer = self._inside(labels, answer_mask) & valid_mask
        elif tool_rows is not None:
            is_answer = self.answer_region(labels) & valid_mask
        else:
            if weights is None:
                weights = self.get_weights_for_batch(None, labels, ignore_index)
            # All vectorized on GPU, single .item() calls at the end
            is_answer = (weights == self.answer_weight) & valid_mask
        total_tokens = valid_mask.sum().item()
        answer_tokens = is_answer.sum().item()

        # Vectorized: check if any answer token exists per sequence [B]
        sequences_with_answers = is_answer.any(dim=1).sum().item()

        return {
            'total_tokens': total_tokens,
            'answer_tokens': answer_tokens,
            'answer_pct': 100.0 * answer_tokens / max(total_tokens, 1),
            'sequences_with_answers': sequences_with_answers,
        }

    def _inside(self, labels: torch.Tensor, answer_mask: Optional[torch.Tensor]) -> torch.Tensor:
        """The answer positions of the configured span source."""
        if self.answer_span == "tags":
            if answer_mask is not None:
                raise ValueError("answer_mask given to an answer_span='tags' weighter")
            return self.answer_region(labels)
        if answer_mask is None:
            raise ValueError(
                "answer_span='offsets' needs answer_mask (bool [B, T]); the batch carries none"
            )
        if answer_mask.shape != labels.shape:
            raise ValueError(f"answer_mask shape {tuple(answer_mask.shape)} != labels {tuple(labels.shape)}")
        return answer_mask.to(device=labels.device, dtype=torch.bool)

    def __repr__(self) -> str:
        return (
            f"AnswerTokenWeighter("
            f"answer_weight={self.answer_weight}, "
            f"default_weight={self.default_weight}, "
            f"tool_answer_weight={self.tool_answer_weight}, "
            f"answer_span={self.answer_span!r}, "
            f"answer_start_id={self.answer_start_id}, "
            f"answer_end_id={self.answer_end_id})"
        )
