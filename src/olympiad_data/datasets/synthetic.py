"""
SyntheticMathDataset - PyTorch IterableDataset for training.

This module provides the main dataset class for training mathematical
reasoning models. It generates problems on-the-fly using the curriculum
mixer, word spinner, and formatter pipeline.

The dataset produces infinite iterations of tokenized problems with
proper label masking for causal language model training:
- Input tokens (question): Masked with -100 (no loss)
- Scratch pad tokens: Included in loss
- Answer tokens: Included in loss

Example:
    >>> from olympiad_data.datasets import SyntheticMathDataset, create_training_dataset
    >>> from torch.utils.data import DataLoader
    >>>
    >>> dataset, tokenizer = create_training_dataset(stage=1)
    >>> dataloader = DataLoader(
    ...     dataset,
    ...     batch_size=32,
    ...     collate_fn=math_collate_fn,
    ... )
    >>> for batch in dataloader:
    ...     input_ids = batch["input_ids"]
    ...     labels = batch["labels"]
    ...     # Train model
"""

from __future__ import annotations

import logging
import threading
from dataclasses import dataclass
from typing import Any, Dict, Iterator, List, Optional, Tuple, TYPE_CHECKING

import torch
from torch.utils.data import IterableDataset

from olympiad_data.core.record_format import token_answer_mask

from olympiad_data.core.constants import (
    DEFAULT_GENERATION_DIFFICULTY,
    normalize_generation_difficulty,
)

if TYPE_CHECKING:
    from olympiad_data.curriculum import CurriculumMixer
    from olympiad_data.language import WordSpinner
    from olympiad_data.core.formatter import ProblemFormatter
    from olympiad_data.core.types import FormattedProblem


__all__ = [
    "SyntheticMathDataset",
    "create_training_dataset",
    "TokenizedSample",
    # Sample length gate (shared with ShardManager)
    "SampleTooLongError",
    "LengthVerdict",
    "LengthGateTelemetry",
    "check_token_length",
    "clip_tokenized_sample",
    "LENGTH_GATE_POLICIES",
    "DEFAULT_MAX_LENGTH_ATTEMPTS",
]


logger = logging.getLogger(__name__)


# ---------------------------------------------------------------------------
# Sample length gate
# ---------------------------------------------------------------------------
#
# The token ceiling is enforced with RIGHT-side truncation and the answer block
# ``<|A|> ... <|/A|>`` is the LAST thing in a formatted sample. An overlong
# sample therefore trains on an *amputated answer* -- and answer tokens carry
# 10-15x loss weight, so the weighting lands on whatever fragment survived the
# cut. Silent clipping is the defect (repair-queue D-9).
#
# The gate below is the authoritative check: it measures the real tokenizer's
# output rather than a char/line proxy. ``symbolic.ledger.Ledger.fits()``
# remains the cheap *pre-flight* an engine-backed builder can run before it
# emits an instance -- its own docstring already defers to "the shard layer's
# tokenizer count", which is this. The two are deliberately different measures
# (proxy vs. authoritative); there is exactly one token-length rule and it
# lives here. Import it, do not re-implement it.

#: Exhaustion policies. ``clip`` preserves shard shape and records the overflow
#: loudly (ERROR log + telemetry counter); ``error`` fails closed.
LENGTH_GATE_POLICIES: Tuple[str, ...] = ("clip", "error")

#: Bounded resample budget. The gate must never spin forever on a stage whose
#: derivation cannot fit at any draw.
DEFAULT_MAX_LENGTH_ATTEMPTS: int = 4


class SampleTooLongError(RuntimeError):
    """A formatted sample exceeded ``max_seq_len`` and could not be resampled."""


@dataclass(frozen=True)
class LengthVerdict:
    """Result of the authoritative token-length check for one sample."""

    token_len: int
    max_seq_len: int

    @property
    def fits(self) -> bool:
        return self.token_len <= self.max_seq_len

    @property
    def overflow(self) -> int:
        """Tokens that would be cut off the RIGHT side (0 when it fits)."""
        return max(0, self.token_len - self.max_seq_len)


def check_token_length(token_ids: Any, max_seq_len: int) -> LengthVerdict:
    """Authoritative length check for a tokenized sample.

    Args:
        token_ids: Anything with ``len()`` -- a list of ids or a 1-D tensor.
        max_seq_len: The hard ceiling (right-side truncation limit).
    """
    return LengthVerdict(token_len=int(len(token_ids)), max_seq_len=int(max_seq_len))


def clip_tokenized_sample(
    sample: Dict[str, Any],
    max_seq_len: int,
) -> Dict[str, Any]:
    """Right-truncate a tokenized sample to ``max_seq_len``.

    This is the LOSSY fallback used only after the resample budget is
    exhausted, and only under the ``clip`` policy. Callers must record the
    exhaustion in telemetry before calling it -- it is not a quiet path.
    """
    return {
        key: (value[:max_seq_len] if torch.is_tensor(value) else value)
        for key, value in sample.items()
    }


def answer_span_mask(formatted: Any, offsets: Any, n_ids: int) -> Optional[torch.Tensor]:
    """bool [n_ids]: the tokens of the boxed answer content, or None.

    The one rule for both training paths (the shards and
    ``SyntheticMathDataset``). None for a record without a character answer
    span (the <|A|> formats).
    A think_boxed record needs the tokenizer's offset mapping; a record whose
    span covers no token raises, because its answer would train unweighted
    without anyone noticing.
    """
    end = getattr(formatted, "answer_end_idx", None)
    if end is None:
        return None
    if offsets is None:
        raise ValueError(
            "the think_boxed record format finds the answer by character offsets; "
            "the tokenizer returned no offset mapping"
        )
    mask = token_answer_mask(offsets, (formatted.answer_start_idx, end))
    if not any(mask):
        raise ValueError(
            f"answer span {formatted.answer_start_idx}:{end} covers no token of {formatted.text!r}"
        )
    mask = mask[:n_ids] + [False] * (n_ids - len(mask))
    return torch.tensor(mask, dtype=torch.bool)


class LengthGateTelemetry:
    """Thread-safe rejection counters for the sample length gate.

    A stage that cannot fit under the ceiling must become *visible* rather than
    silently lossy, so every rejected draw and every exhausted slot is counted
    per stage. ``snapshot()`` is picklable and ``merge()`` folds a worker
    process's snapshot back into the parent (parallel warmup runs shard
    generation in a ``ProcessPoolExecutor``).
    """

    __slots__ = ("_lock", "_by_stage")

    def __init__(self) -> None:
        self._lock = threading.Lock()
        self._by_stage: Dict[str, Dict[str, int]] = {}

    def _bucket_locked(self, stage: Any) -> Dict[str, int]:
        key = str(stage)
        bucket = self._by_stage.get(key)
        if bucket is None:
            bucket = {"rejected": 0, "exhausted": 0, "max_token_len": 0}
            self._by_stage[key] = bucket
        return bucket

    def record_rejection(self, stage: Any, token_len: int) -> None:
        """One draw exceeded the ceiling and is being resampled."""
        with self._lock:
            bucket = self._bucket_locked(stage)
            bucket["rejected"] += 1
            bucket["max_token_len"] = max(bucket["max_token_len"], int(token_len))

    def record_exhaustion(self, stage: Any, token_len: int) -> None:
        """The resample budget ran out; this slot is lossy or fails closed."""
        with self._lock:
            bucket = self._bucket_locked(stage)
            bucket["exhausted"] += 1
            bucket["max_token_len"] = max(bucket["max_token_len"], int(token_len))

    def merge(self, snapshot: Dict[str, Any]) -> None:
        """Fold another gate's ``snapshot()`` (e.g. from a worker process) in."""
        for key, counts in (snapshot.get("by_stage") or {}).items():
            with self._lock:
                bucket = self._bucket_locked(key)
                bucket["rejected"] += int(counts.get("rejected", 0))
                bucket["exhausted"] += int(counts.get("exhausted", 0))
                bucket["max_token_len"] = max(
                    bucket["max_token_len"], int(counts.get("max_token_len", 0))
                )

    @property
    def total_rejected(self) -> int:
        with self._lock:
            return sum(b["rejected"] for b in self._by_stage.values())

    @property
    def total_exhausted(self) -> int:
        with self._lock:
            return sum(b["exhausted"] for b in self._by_stage.values())

    def stage_counts(self, stage: Any) -> Dict[str, int]:
        with self._lock:
            return dict(self._bucket_locked(stage))

    def snapshot(self) -> Dict[str, Any]:
        with self._lock:
            return {
                "rejected": sum(b["rejected"] for b in self._by_stage.values()),
                "exhausted": sum(b["exhausted"] for b in self._by_stage.values()),
                "max_token_len": max(
                    (b["max_token_len"] for b in self._by_stage.values()), default=0
                ),
                "by_stage": {k: dict(v) for k, v in self._by_stage.items()},
            }

    def reset(self) -> None:
        with self._lock:
            self._by_stage.clear()


@dataclass
class TokenizedSample:
    """
    A tokenized training sample.

    Attributes:
        input_ids: Token IDs for the full sequence
        attention_mask: Attention mask (1 for real tokens, 0 for padding)
        labels: Target labels (-100 for masked positions, token_ids for targets)
        stage: Curriculum stage of the source problem
        problem_type: Type of the source problem
    """
    input_ids: torch.Tensor
    attention_mask: torch.Tensor
    labels: torch.Tensor
    stage: int
    problem_type: str


class SyntheticMathDataset(IterableDataset):
    """
    PyTorch IterableDataset for synthetic math training data.

    This dataset generates problems infinitely on-the-fly, making it
    suitable for training with arbitrary numbers of steps. Each iteration
    yields a tokenized sample with:
    - input_ids: Full tokenized sequence
    - attention_mask: 1s for real tokens, 0s for padding
    - labels: -100 for input (question), token_ids for scratch+answer

    The dataset integrates:
    - CurriculumMixer: For curriculum-aware problem generation
    - WordSpinner: For linguistic variation
    - ProblemFormatter: For structured output formatting
    - MaskedTokenizer: For progressive vocabulary revelation

    Attributes:
        tokenizer: Tokenizer (MaskedTokenizer or HuggingFace tokenizer)
        curriculum_mixer: CurriculumMixer instance for problem generation
        word_spinner: WordSpinner for phrase variation
        formatter: ProblemFormatter for output formatting
        max_seq_len: Maximum sequence length (default 512)

    Example:
        >>> from torch.utils.data import DataLoader
        >>> dataset = SyntheticMathDataset(
        ...     tokenizer=tokenizer,
        ...     curriculum_mixer=mixer,
        ...     word_spinner=spinner,
        ...     formatter=formatter,
        ... )
        >>> loader = DataLoader(dataset, batch_size=32)
        >>> batch = next(iter(loader))
    """

    def __init__(
        self,
        tokenizer: Any,
        curriculum_mixer: "CurriculumMixer",
        word_spinner: "WordSpinner",
        formatter: "ProblemFormatter",
        max_seq_len: int = 512,
        max_length_attempts: int = DEFAULT_MAX_LENGTH_ATTEMPTS,
        length_gate_policy: str = "clip",
        enforce_length_gate: bool = True,
    ):
        """
        Initialize SyntheticMathDataset.

        Args:
            tokenizer: Tokenizer instance (MaskedTokenizer or HuggingFace)
            curriculum_mixer: CurriculumMixer for problem generation
            word_spinner: WordSpinner for phrase variation
            formatter: ProblemFormatter for output formatting
            max_seq_len: Maximum sequence length (truncation limit)
            max_length_attempts: Bounded resample budget for an overlong draw.
            length_gate_policy: What to do when that budget is exhausted --
                ``"clip"`` (right-truncate, counted + logged at ERROR) or
                ``"error"`` (raise :class:`SampleTooLongError`).
            enforce_length_gate: Set False only to reproduce the pre-D-9
                silently-clipping behaviour.
        """
        super().__init__()
        self.tokenizer = tokenizer
        self.curriculum_mixer = curriculum_mixer
        self.word_spinner = word_spinner
        self.formatter = formatter
        self.max_seq_len = max_seq_len

        if length_gate_policy not in LENGTH_GATE_POLICIES:
            raise ValueError(
                f"length_gate_policy must be one of {LENGTH_GATE_POLICIES}, "
                f"got {length_gate_policy!r}"
            )
        self.max_length_attempts = max(1, int(max_length_attempts))
        self.length_gate_policy = length_gate_policy
        self.enforce_length_gate = bool(enforce_length_gate)
        #: Rejection/exhaustion counters -- the visibility half of the gate.
        self.length_gate = LengthGateTelemetry()

        # Get special token IDs
        self._setup_special_tokens()

    def _setup_special_tokens(self) -> None:
        """Set up special token IDs from the tokenizer."""
        # Try to get pad token ID
        if hasattr(self.tokenizer, "pad_token_id") and self.tokenizer.pad_token_id is not None:
            self.pad_token_id = self.tokenizer.pad_token_id
        else:
            # Fall back to EOS token
            self.pad_token_id = getattr(self.tokenizer, "eos_token_id", 0)

        # Get EOS token ID
        self.eos_token_id = getattr(self.tokenizer, "eos_token_id", None)

    def __iter__(self) -> Iterator[Dict[str, torch.Tensor]]:
        """
        Iterate over the dataset infinitely.

        Yields:
            Dict with:
            - input_ids: Tokenized sequence
            - attention_mask: Attention mask
            - labels: Labels for training (with -100 masking)
            - stage: Problem stage
            - problem_type: Problem type string
        """
        while True:
            try:
                sample = self._generate_sample()
                yield sample
            except SampleTooLongError:
                # Fail closed. The `error` policy is an explicit request to
                # stop rather than train on an amputated answer, so this must
                # NOT be swallowed by the generic retry below.
                raise
            except Exception as e:
                logger.warning(f"Error generating sample: {e}")
                # Continue to next sample on error
                continue

    def _generate_sample(self) -> Dict[str, torch.Tensor]:
        """
        Generate a single tokenized sample.

        Applies the sample length gate (D-9): an overlong draw is REJECTED and
        resampled rather than right-clipped, because the clip lands on the
        answer block. The resample budget is bounded; exhaustion is counted and
        logged at ERROR so a stage that cannot fit is visible.

        Returns:
            Dictionary with tokenized tensors and metadata
        """
        attempts = self.max_length_attempts if self.enforce_length_gate else 1
        overlong: Optional[Tuple[Dict[str, torch.Tensor], LengthVerdict]] = None

        for _attempt in range(attempts):
            # 1. Generate problem from curriculum mixer
            problem = self.curriculum_mixer.generate_single()

            # 2. Apply word spinning
            spun_problem = self.word_spinner.spin_problem(problem)

            # 3. Format with special tokens
            formatted = self.formatter.format(spun_problem)

            # 4. Tokenize and create labels (no truncation happens here)
            tokenized = self._tokenize(formatted)

            if not self.enforce_length_gate:
                return clip_tokenized_sample(tokenized, self.max_seq_len)

            verdict = check_token_length(tokenized["input_ids"], self.max_seq_len)
            if verdict.fits:
                return tokenized

            self.length_gate.record_rejection(tokenized["stage"], verdict.token_len)
            overlong = (tokenized, verdict)

        # Resample budget exhausted: this stage could not produce a fitting
        # draw. Never silent -- count it, name it, then apply the policy.
        assert overlong is not None  # attempts >= 1 and every draw overflowed
        tokenized, verdict = overlong
        self.length_gate.record_exhaustion(tokenized["stage"], verdict.token_len)
        logger.error(
            "Length gate exhausted for stage %s after %d attempts: %d tokens > "
            "max_seq_len=%d (overflow=%d). The right-side cut removes the answer "
            "block; shrink the instance for this stage.",
            tokenized["stage"], attempts, verdict.token_len,
            self.max_seq_len, verdict.overflow,
        )
        if self.length_gate_policy == "error":
            raise SampleTooLongError(
                f"stage {tokenized['stage']}: {verdict.token_len} tokens exceeds "
                f"max_seq_len={self.max_seq_len} after {attempts} attempts"
            )
        return clip_tokenized_sample(tokenized, self.max_seq_len)

    def _tokenize(self, formatted: "FormattedProblem") -> Dict[str, torch.Tensor]:
        """
        Tokenize a formatted problem with label masking.

        The input (question) portion is masked in labels with -100,
        so only the scratch pad and answer contribute to the loss.

        Args:
            formatted: FormattedProblem with text and indices

        Returns:
            Dictionary containing:
            - input_ids: Token IDs tensor [seq_len]
            - attention_mask: Attention mask tensor [seq_len]
            - labels: Label tensor with -100 masking [seq_len]
            - stage: Problem stage (int)
            - problem_type: Problem type (str)
        """
        text = formatted.text

        if getattr(formatted, "answer_end_idx", None) is not None:
            return self._tokenize_offsets(formatted)

        # Tokenize the full text
        if hasattr(self.tokenizer, "encode"):
            token_ids = self.tokenizer.encode(
                text,
                add_special_tokens=True,
            )
        else:
            # Fallback for tokenizers without encode method
            encoded = self.tokenizer(text, return_tensors=None)
            token_ids = encoded["input_ids"]

        # Add EOS token if not present
        if self.eos_token_id is not None and token_ids[-1] != self.eos_token_id:
            token_ids = token_ids + [self.eos_token_id]

        # NO truncation here. The length gate in `_generate_sample` decides
        # what happens to an overlong sample; clipping it silently at this
        # point is exactly the D-9 defect (the cut eats the answer block).
        seq_len = len(token_ids)

        # Create attention mask (1 for all tokens before padding)
        attention_mask = [1] * seq_len

        # Find token position where scratch pad starts
        # We need to find the token position corresponding to scratch_start_idx
        input_end_token_pos = self._find_token_position(
            text, formatted.scratch_start_idx, token_ids
        )

        # Create labels: -100 for input (masked), token_ids for scratch+answer
        labels = [-100] * input_end_token_pos + token_ids[input_end_token_pos:]

        # Ensure labels has same length as input_ids
        labels = labels[:seq_len]

        # Convert to tensors
        return {
            "input_ids": torch.tensor(token_ids, dtype=torch.long),
            "attention_mask": torch.tensor(attention_mask, dtype=torch.long),
            "labels": torch.tensor(labels, dtype=torch.long),
            "stage": formatted.stage,
            "problem_type": formatted.problem.problem_type,
        }

    def _tokenize_offsets(self, formatted: "FormattedProblem") -> Dict[str, torch.Tensor]:
        """Tokenize a record that carries a character answer span (think_boxed).

        One encoding with the offset mapping, as the shard path does: the
        first supervised token is the first whose start is at or after
        ``scratch_start_idx`` (the ``think_open`` character), and
        ``answer_mask`` marks the tokens of the boxed content
        (``answer_span_mask``). The record already ends with the base EOS.
        """
        text = formatted.text
        encoded = self.tokenizer(text, return_tensors=None, return_offsets_mapping=True, add_special_tokens=True)
        token_ids = list(encoded["input_ids"])
        offsets = encoded.get("offset_mapping")
        if offsets is None:
            raise ValueError("the think_boxed record needs a tokenizer that returns an offset mapping")
        input_end_token_pos = next(
            (i for i, (start, _end) in enumerate(offsets) if start >= formatted.scratch_start_idx), len(token_ids)
        )
        if self.eos_token_id is not None and token_ids[-1] != self.eos_token_id:
            raise ValueError(f"a think_boxed record must end with the base EOS id {self.eos_token_id}: {text[-60:]!r}")
        seq_len = len(token_ids)
        labels = [-100] * input_end_token_pos + token_ids[input_end_token_pos:]
        return {
            "input_ids": torch.tensor(token_ids, dtype=torch.long),
            "attention_mask": torch.ones(seq_len, dtype=torch.long),
            "labels": torch.tensor(labels, dtype=torch.long),
            "answer_mask": answer_span_mask(formatted, offsets, seq_len),
            "stage": formatted.stage,
            "problem_type": formatted.problem.problem_type,
        }

    def _find_token_position(
        self,
        text: str,
        char_idx: int,
        token_ids: List[int],
    ) -> int:
        """
        Find the token position corresponding to a character index.

        Uses the tokenizer to map character positions to token positions
        by decoding progressively.

        Args:
            text: Original text
            char_idx: Character index to find
            token_ids: List of token IDs

        Returns:
            Token position (0-indexed)
        """
        # Simple approach: tokenize the prefix and count tokens
        prefix = text[:char_idx]

        if hasattr(self.tokenizer, "encode"):
            prefix_tokens = self.tokenizer.encode(
                prefix,
                add_special_tokens=True,
            )
        else:
            encoded = self.tokenizer(prefix, return_tensors=None)
            prefix_tokens = encoded["input_ids"]

        # The token position is approximately the length of prefix tokens
        # We subtract 1 to account for any special tokens at the start
        token_pos = len(prefix_tokens)

        # Clamp to valid range
        return min(token_pos, len(token_ids))

    def set_stage(self, stage: int) -> None:
        """
        Set the curriculum stage.

        Args:
            stage: New stage number (1-11)
        """
        self.curriculum_mixer.set_stage(stage)

        # Update tokenizer tier if it's a MaskedTokenizer
        if hasattr(self.tokenizer, "set_tier_from_stage"):
            self.tokenizer.set_tier_from_stage(stage)

    def set_difficulty(self, difficulty: float) -> None:
        """
        Set the difficulty level.

        Args:
            difficulty: Difficulty (0.0-1.0)
        """
        self.curriculum_mixer.set_difficulty(difficulty)

    @property
    def current_stage(self) -> int:
        """Get current curriculum stage."""
        return self.curriculum_mixer.current_stage


def create_training_dataset(
    stage: int = 1,
    tokenizer_name: str = "bigcode/starcoder2-15b",
    max_seq_len: int = 512,
    difficulty: float = DEFAULT_GENERATION_DIFFICULTY,
    seed: Optional[int] = None,
    use_masked_tokenizer: bool = True,
    format_mode: str = "structured",
    max_length_attempts: int = DEFAULT_MAX_LENGTH_ATTEMPTS,
    length_gate_policy: str = "clip",
    record_format: Optional[Any] = None,
) -> Tuple["SyntheticMathDataset", Any]:
    """
    Convenience function to create a training dataset.

    Sets up everything needed for training at a given curriculum stage,
    including the tokenizer, curriculum mixer, word spinner, and formatter.

    Args:
        stage: Curriculum stage (1-11)
        tokenizer_name: HuggingFace tokenizer name or path
        max_seq_len: Maximum sequence length
        difficulty: Base difficulty level (0.0-1.0)
        seed: Random seed for reproducibility
        use_masked_tokenizer: Whether to wrap with MaskedTokenizer
        format_mode: Problem format mode ("structured" or "minimal")
        record_format: the ``data.record_format`` block
            (``core.record_format.RecordFormatConfig``) or None. With
            ``mode: think_boxed`` the tokenizer and formatter come from
            ``vocab.build_augmented_tokenizer`` (the trainer's builder: the
            record tokens added, the base EOS), samples carry ``answer_mask``,
            and the full vocabulary is visible (tier 10, no Olympiad tiers).

    Returns:
        Tuple of (SyntheticMathDataset, tokenizer)

    Example:
        >>> dataset, tokenizer = create_training_dataset(stage=1)
        >>> from torch.utils.data import DataLoader
        >>> loader = DataLoader(dataset, batch_size=32)
    """
    difficulty = normalize_generation_difficulty(difficulty)

    # Import required components
    from transformers import AutoTokenizer

    from olympiad_data.curriculum import CurriculumMixer
    from olympiad_data.language import WordSpinner, PHRASE_BANKS
    from olympiad_data.core.formatter import ProblemFormatter

    from .tokenizer import MaskedTokenizer, get_tier_for_stage

    if record_format is not None and record_format.enabled:
        from olympiad_data.vocab import build_augmented_tokenizer

        base_tokenizer, formatter = build_augmented_tokenizer(
            tokenizer_name=tokenizer_name, format_mode=format_mode, record_format=record_format
        )
        tokenizer = (
            MaskedTokenizer(base_tokenizer, tier=10, olympiad_vocabulary=False)
            if use_masked_tokenizer else base_tokenizer
        )
        dataset = SyntheticMathDataset(
            tokenizer=tokenizer,
            curriculum_mixer=CurriculumMixer(current_stage=stage, difficulty=difficulty, seed=seed),
            word_spinner=WordSpinner(PHRASE_BANKS, seed=seed),
            formatter=formatter,
            max_seq_len=max_seq_len,
            max_length_attempts=max_length_attempts,
            length_gate_policy=length_gate_policy,
        )
        return dataset, tokenizer

    # Load base tokenizer
    base_tokenizer = AutoTokenizer.from_pretrained(tokenizer_name)

    # Set up padding token if not present
    if base_tokenizer.pad_token is None:
        base_tokenizer.pad_token = base_tokenizer.eos_token
        base_tokenizer.pad_token_id = base_tokenizer.eos_token_id

    # Wrap with MaskedTokenizer if requested
    if use_masked_tokenizer:
        tier = get_tier_for_stage(stage)
        tokenizer = MaskedTokenizer(base_tokenizer, tier=tier)
    else:
        tokenizer = base_tokenizer

    # Create curriculum mixer
    curriculum_mixer = CurriculumMixer(
        current_stage=stage,
        difficulty=difficulty,
        seed=seed,
    )

    # Create word spinner
    word_spinner = WordSpinner(PHRASE_BANKS, seed=seed)

    # Create formatter with specified format mode
    formatter = ProblemFormatter(format_mode=format_mode)

    # Create dataset
    dataset = SyntheticMathDataset(
        tokenizer=tokenizer,
        curriculum_mixer=curriculum_mixer,
        word_spinner=word_spinner,
        formatter=formatter,
        max_seq_len=max_seq_len,
        max_length_attempts=max_length_attempts,
        length_gate_policy=length_gate_policy,
    )

    return dataset, tokenizer
