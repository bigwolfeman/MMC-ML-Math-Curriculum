"""
MaskedTokenizer for progressive vocabulary revelation.

This module provides a tokenizer wrapper that implements the vocabulary
tier system from the olympiad_data specification. It progressively reveals
tokens as the model advances through curriculum stages.

Vocabulary Tiers:
    Tier 0: Structure tokens, newline (always revealed)
    Tier 1: Digits 0-9 (Stage 1)
    Tier 2: Basic operators +, -, *, /, =, (, ), ., ,, !, <, > (Stage 1-2)
        - UTF-8: x (mult), / (div), . (middle dot), +/- , sqrt, deg, ~ , ≈
    Tier 3: LaTeX: \\, frac, {, }, ^, _, sqrt, cdot, times, div, pm (Stage 3)
    Tier 4: Variables: x, y, z, n, k, a, b, c, m, p, q + uppercase (Stage 4-5)
    Tier 5: Extended math + number theory: mod, equiv, pmod, gcd, lcm (Stage 6)
        - UTF-8: ≡ (congruence), ∤ (does not divide), -> (arrow)
    Tier 6: Greek + geometry: pi, theta, circ, triangle, angle, binom (Stage 7-8)
        - UTF-8: π, ∠, △
    Tier 7: Basic English: the, a, an, is, are, of, to, and, or, if, then (Stage 10)
    Tier 8: Math vocabulary: sum, product, difference, quotient, remainder (Stage 10)
    Tier 9: Word problem vocabulary: has, gives, receives, total, left, many (Stage 10)
    Tier 10+: Full vocabulary (Stage 11+)

Example:
    >>> from olympiad_data.datasets import MaskedTokenizer
    >>> from transformers import AutoTokenizer
    >>>
    >>> base_tokenizer = AutoTokenizer.from_pretrained("bigcode/starcoder2-15b")
    >>> masked_tokenizer = MaskedTokenizer(base_tokenizer, tier=2)
    >>>
    >>> # Encode with tier-appropriate masking
    >>> encoded = masked_tokenizer.encode("Calculate 47 + 38")
"""

from __future__ import annotations

import re
from dataclasses import dataclass, field
from typing import Any, Dict, List, Optional, Set, Tuple, Union

from olympiad_data.core.tokens import TokenConfig, get_all_special_tokens


__all__ = [
    "MaskedTokenizer",
    "VocabularyTier",
    "TIER_TOKENS",
    "STAGE_TO_TIER",
    "get_tier_for_stage",
]


# Mapping from curriculum stage to vocabulary tier
# Each stage unlocks UP TO AND INCLUDING the specified tier (cumulative)
STAGE_TO_TIER: Dict[int, int] = {
    1: 2,   # Counting: Digits + basic operators (+, -, *, /, =, !)
    2: 2,   # Arithmetic: Same as stage 1 (use * not \times)
    3: 3,   # Fractions: LaTeX (frac, sqrt, times, div, pm)
    4: 4,   # Pre-Algebra: Variables (x, y, z, a-z, A-Z)
    5: 4,   # Algebra: Variables + quadratics (same tier)
    6: 5,   # Algebra 2 bridge: Extended math (mod, equiv, pmod, gcd, lcm)
    7: 6,   # Algebraic strategy: Greek/root symbols and advanced notation
    8: 6,   # Number theory strategy: residues, gcd, valuations
    9: 6,   # Advanced: Same as Stage 8
    10: 9,  # Word Problems: English vocabulary
    11: 10, # Full: Full vocabulary (no masking)
}


def get_tier_for_stage(stage: int) -> int:
    """
    Get the vocabulary tier unlocked at a given curriculum stage.

    Args:
        stage: Curriculum stage (1-11)

    Returns:
        Vocabulary tier (0-10)
    """
    if stage < 1:
        return 0
    if stage > 11:
        return 10
    return STAGE_TO_TIER.get(stage, 10)


@dataclass
class VocabularyTier:
    """
    Definition of a vocabulary tier.

    Each tier contains specific tokens or patterns that are revealed
    at that level of the curriculum.

    Attributes:
        tier: Tier number (0-10)
        name: Human-readable tier name
        patterns: Regex patterns matching tokens in this tier
        tokens: Explicit list of tokens in this tier
        description: Description of tier contents
    """
    tier: int
    name: str
    patterns: List[str] = field(default_factory=list)
    tokens: List[str] = field(default_factory=list)
    description: str = ""


# Define token patterns for each tier
TIER_TOKENS: Dict[int, VocabularyTier] = {
    0: VocabularyTier(
        tier=0,
        name="Structure",
        tokens=[
            "<|S|>", "<|/S|>", "<|A|>", "<|/A|>", "<|pad|>", "<|eos|>",
            "\n", " ",
        ] + [f"<|{i}|>" for i in range(10)],  # Wrapped step tokens
        description="Structure tokens and whitespace (always revealed)",
    ),
    1: VocabularyTier(
        tier=1,
        name="Digits",
        tokens=list("0123456789"),
        patterns=[r"^[0-9]+$"],
        description="Digits 0-9",
    ),
    2: VocabularyTier(
        tier=2,
        name="Basic Operators",
        tokens=[
            # ASCII operators and punctuation
            "+", "-", "*", "/", "=", "(", ")", ".", ",", "$", "?", "!", "<", ">", ":", ";",
            # UTF-8 multiplication and division variants
            "×",  # U+00D7 multiplication sign
            "÷",  # U+00F7 division sign
            "·",  # U+00B7 middle dot (multiplication)
            # Plus-minus and approximation
            "±",  # U+00B1 plus-minus
            "~",  # ASCII tilde (approximately)
            "≈",  # U+2248 approximately equal
            # Square root and degree
            "√",  # U+221A square root
            "°",  # U+00B0 degree symbol
        ],
        description="Basic arithmetic operators, punctuation, comparisons, and UTF-8 math symbols",
    ),
    3: VocabularyTier(
        tier=3,
        name="LaTeX Basic",
        tokens=["\\", "{", "}", "^", "_", "[", "]",
                "frac", "sqrt", "cdot", "times", "div", "pm", "mp", "ne", "le", "ge",
                "left", "right"],
        patterns=[r"^\\?(frac|sqrt|cdot|times|div|pm|mp|ne|le|ge|left|right)$"],
        description="LaTeX commands for fractions, operations, and delimiters",
    ),
    4: VocabularyTier(
        tier=4,
        name="Variables",
        # Lowercase and uppercase single letters for variables
        tokens=list("xyzabcmnpqkrlstdewfghij") + list("XYZABCMNPQKRLSTDEWFGHIJ"),
        patterns=[r"^[a-zA-Z]$"],
        description="Single-letter variables (lower and uppercase)",
    ),
    5: VocabularyTier(
        tier=5,
        name="Extended Math and Number Theory",
        tokens=[
            # Trig and calculus
            "sin", "cos", "tan", "log", "ln", "lim", "sum", "prod", "int",
            # Number theory
            "mod", "equiv", "pmod", "gcd", "GCD", "lcm", "mid", "nmid", "divides",
            # Other notation
            "text", "mathrm", "mathbf",
            # UTF-8 number theory and relation symbols
            "≡",  # U+2261 congruence/identical to
            "===",  # ASCII equivalent of ≡
            "∤",  # U+2224 does not divide
            "→",  # U+2192 arrow (implies)
            "->",  # ASCII arrow alternative
        ],
        patterns=[
            r"^\\?(sin|cos|tan|log|ln|lim|sum|prod|int)$",
            r"^\\?(mod|equiv|pmod|gcd|lcm|mid|nmid|divides)$",
            r"^\\?(text|mathrm|mathbf)$",
        ],
        description="Extended mathematical functions and number theory notation",
    ),
    6: VocabularyTier(
        tier=6,
        name="Greek Letters and Geometry",
        tokens=[
            # Greek letters
            "pi", "theta", "alpha", "beta", "gamma", "delta", "epsilon",
            "lambda", "sigma", "omega", "phi", "psi", "mu", "nu", "rho", "tau",
            # Geometry notation
            "circ", "triangle", "angle", "overline", "perp", "parallel",
            "degree", "degrees",  # ASCII words for degree symbol
            # Combinatorics
            "binom", "choose", "perm",
            # UTF-8 Greek and geometry symbols
            "π",  # U+03C0 pi
            "∠",  # U+2220 angle
            "△",  # U+25B3 triangle
        ],
        patterns=[
            r"^\\?(pi|theta|alpha|beta|gamma|delta|epsilon|lambda|sigma|omega|phi|psi|mu|nu|rho|tau)$",
            r"^\\?(circ|triangle|angle|overline|perp|parallel)$",
            r"^\\?(binom|choose|perm)$",
        ],
        description="Greek letters, geometry notation, and combinatorics",
    ),
    7: VocabularyTier(
        tier=7,
        name="Basic English",
        tokens=["the", "a", "an", "is", "are", "of", "to", "and", "or", "if", "then",
                "that", "this", "what", "how", "find", "solve", "calculate", "compute"],
        description="Basic English words for math problems",
    ),
    8: VocabularyTier(
        tier=8,
        name="Math Vocabulary",
        tokens=["sum", "product", "difference", "quotient", "remainder", "factor",
                "multiple", "divisor", "prime", "even", "odd", "integer", "number",
                "value", "result", "answer", "solution", "equation", "expression"],
        description="Mathematical vocabulary",
    ),
    9: VocabularyTier(
        tier=9,
        name="Word Problem Vocabulary",
        tokens=["has", "have", "gives", "gave", "receives", "received", "gets",
                "total", "left", "many", "more", "less", "than", "each", "every",
                "all", "some", "first", "second", "third", "last", "remaining"],
        description="Word problem context vocabulary",
    ),
    10: VocabularyTier(
        tier=10,
        name="Full Vocabulary",
        tokens=[],  # All tokens allowed
        patterns=[],  # No restrictions
        description="Full vocabulary (no masking)",
    ),
}


class MaskedTokenizer:
    """
    Tokenizer wrapper with progressive vocabulary masking.

    Wraps a HuggingFace tokenizer and provides vocabulary tier-based
    masking for progressive curriculum training. Tokens outside the
    current tier are replaced with a mask token.

    Attributes:
        tokenizer: Base HuggingFace tokenizer
        tier: Current vocabulary tier (0-10)
        mask_token_id: Token ID used for masked tokens
        special_token_ids: Set of special token IDs (never masked)

    Example:
        >>> from transformers import AutoTokenizer
        >>> base = AutoTokenizer.from_pretrained("bigcode/starcoder2-15b")
        >>> masked = MaskedTokenizer(base, tier=2)
        >>> tokens = masked.encode("Calculate $7 + 5$?")
    """

    def __init__(
        self,
        tokenizer: Any,
        tier: int = 10,
        mask_token: str = "<|mask|>",
        olympiad_vocabulary: bool = True,
    ):
        """
        Initialize MaskedTokenizer.

        Args:
            tokenizer: HuggingFace tokenizer instance
            tier: Initial vocabulary tier (0-10)
            mask_token: Token string to use for masking
            olympiad_vocabulary: True (default) adds the 17 olympiad special
                tokens and ``mask_token`` when missing. False (the think_boxed
                record format, whose tokenizer holds exactly its configured
                tokens) adds nothing; with no mask token there are no tiers,
                so the tier is fixed at 10 (full vocabulary) and a lower tier
                raises.
        """
        self.tokenizer = tokenizer
        self.olympiad_vocabulary = bool(olympiad_vocabulary)
        if not self.olympiad_vocabulary and tier < 10:
            raise ValueError(
                f"tier={tier} needs the olympiad vocabulary (a mask token); "
                "olympiad_vocabulary=False is full vocabulary, tier 10"
            )
        self._tier = max(0, min(10, tier))
        self.mask_token = mask_token

        if self.olympiad_vocabulary:
            # Add special tokens if not present
            self._setup_special_tokens()
        else:
            self.mask_token_id = None
            self.special_token_ids = set(self.tokenizer.all_special_ids)

        # Cache for tier membership checking
        self._tier_vocab_cache: Dict[int, Set[int]] = {}
        self._build_tier_cache()

    def _setup_special_tokens(self) -> None:
        """Add olympiad_data special tokens to the tokenizer."""
        special_tokens = get_all_special_tokens()

        # Add mask token
        if self.mask_token not in self.tokenizer.get_vocab():
            special_tokens.append(self.mask_token)

        # Add special tokens
        existing_specials = set(self.tokenizer.all_special_tokens)
        new_tokens = [t for t in special_tokens if t not in existing_specials
                      and t not in self.tokenizer.get_vocab()]

        if new_tokens:
            self.tokenizer.add_special_tokens(
                {"additional_special_tokens": new_tokens}
            )

        # Get mask token ID
        self.mask_token_id = self.tokenizer.convert_tokens_to_ids(self.mask_token)

        # Get special token IDs (never masked)
        self.special_token_ids = set(self.tokenizer.all_special_ids)

    def _build_tier_cache(self) -> None:
        """Build cache of token IDs for each tier."""
        vocab = self.tokenizer.get_vocab()

        for tier_num in range(11):
            tier_def = TIER_TOKENS.get(tier_num)
            if tier_def is None:
                continue

            tier_token_ids: Set[int] = set()

            # Add explicit tokens
            for token in tier_def.tokens:
                if token in vocab:
                    tier_token_ids.add(vocab[token])
                # Also try with Byte-level BPE prefix
                bpe_token = f"Ġ{token}"
                if bpe_token in vocab:
                    tier_token_ids.add(vocab[bpe_token])

            # Add pattern-matched tokens
            for pattern in tier_def.patterns:
                regex = re.compile(pattern)
                for token, token_id in vocab.items():
                    # Remove BPE prefix for matching
                    clean_token = token.lstrip("Ġ").strip()
                    if regex.match(clean_token):
                        tier_token_ids.add(token_id)

            self._tier_vocab_cache[tier_num] = tier_token_ids

    def _get_allowed_token_ids(self, tier: int) -> Set[int]:
        """Get all token IDs allowed at a given tier (cumulative)."""
        allowed = set(self.special_token_ids)
        for t in range(tier + 1):
            allowed.update(self._tier_vocab_cache.get(t, set()))
        return allowed

    @property
    def tier(self) -> int:
        """Get current vocabulary tier."""
        return self._tier

    @tier.setter
    def tier(self, value: int) -> None:
        """Set vocabulary tier."""
        if not self.olympiad_vocabulary and value < 10:
            raise ValueError("olympiad_vocabulary=False has no tiers below 10")
        self._tier = max(0, min(10, value))

    def set_tier_from_stage(self, stage: int) -> None:
        """Set tier based on curriculum stage.

        Without the olympiad vocabulary there are no tiers: the tier stays 10
        for every stage (full vocabulary, set at construction).
        """
        if not self.olympiad_vocabulary:
            return
        self._tier = get_tier_for_stage(stage)

    def encode(
        self,
        text: str,
        add_special_tokens: bool = True,
        **kwargs,
    ) -> List[int]:
        """
        Encode text with tier-based masking.

        Args:
            text: Text to encode
            add_special_tokens: Whether to add special tokens
            **kwargs: Additional arguments to pass to base tokenizer

        Returns:
            List of token IDs (with masking applied if tier < 10)
        """
        # Encode with base tokenizer
        token_ids = self.tokenizer.encode(
            text,
            add_special_tokens=add_special_tokens,
            **kwargs,
        )

        # Apply tier masking if not at full vocabulary
        if self._tier < 10:
            allowed = self._get_allowed_token_ids(self._tier)
            token_ids = [
                tid if tid in allowed else self.mask_token_id
                for tid in token_ids
            ]

        return token_ids

    def decode(
        self,
        token_ids: List[int],
        skip_special_tokens: bool = False,
        **kwargs,
    ) -> str:
        """
        Decode token IDs to text.

        Args:
            token_ids: List of token IDs
            skip_special_tokens: Whether to skip special tokens
            **kwargs: Additional arguments to pass to base tokenizer

        Returns:
            Decoded text string
        """
        return self.tokenizer.decode(
            token_ids,
            skip_special_tokens=skip_special_tokens,
            **kwargs,
        )

    def __call__(
        self,
        text: Union[str, List[str]],
        padding: bool = False,
        truncation: bool = False,
        max_length: Optional[int] = None,
        return_tensors: Optional[str] = None,
        **kwargs,
    ) -> Dict[str, Any]:
        """
        Tokenize text with full options.

        Args:
            text: Text or list of texts to tokenize
            padding: Whether to pad sequences
            truncation: Whether to truncate sequences
            max_length: Maximum sequence length
            return_tensors: Tensor format ("pt", "tf", or None)
            **kwargs: Additional arguments

        Returns:
            Dictionary with input_ids, attention_mask, etc.
        """
        # Use base tokenizer first
        encoded = self.tokenizer(
            text,
            padding=padding,
            truncation=truncation,
            max_length=max_length,
            return_tensors=return_tensors,
            **kwargs,
        )

        # Apply tier masking to input_ids
        if self._tier < 10:
            allowed = self._get_allowed_token_ids(self._tier)

            if return_tensors == "pt":
                import torch
                mask = torch.tensor([
                    [tid.item() not in allowed for tid in row]
                    for row in encoded["input_ids"]
                ])
                encoded["input_ids"][mask] = self.mask_token_id
            elif return_tensors is None:
                if isinstance(encoded["input_ids"][0], list):
                    # Batch
                    encoded["input_ids"] = [
                        [tid if tid in allowed else self.mask_token_id for tid in row]
                        for row in encoded["input_ids"]
                    ]
                else:
                    # Single
                    encoded["input_ids"] = [
                        tid if tid in allowed else self.mask_token_id
                        for tid in encoded["input_ids"]
                    ]

        return encoded

    @property
    def vocab_size(self) -> int:
        """Get vocabulary size."""
        return self.tokenizer.vocab_size

    @property
    def pad_token_id(self) -> int:
        """Get padding token ID."""
        return self.tokenizer.pad_token_id

    @property
    def eos_token_id(self) -> int:
        """Get end-of-sequence token ID."""
        return self.tokenizer.eos_token_id

    def get_vocab(self) -> Dict[str, int]:
        """Get vocabulary dictionary."""
        return self.tokenizer.get_vocab()

    def convert_tokens_to_ids(self, tokens: Union[str, List[str]]) -> Union[int, List[int]]:
        """Convert tokens to IDs."""
        return self.tokenizer.convert_tokens_to_ids(tokens)

    def convert_ids_to_tokens(self, ids: Union[int, List[int]]) -> Union[str, List[str]]:
        """Convert IDs to tokens."""
        return self.tokenizer.convert_ids_to_tokens(ids)

    def get_vocab_mask(self, device=None) -> "torch.Tensor":
        """
        Get a boolean mask for allowed vocabulary at current tier.

        This mask is used to constrain model outputs during training
        by setting logits for disallowed tokens to -inf.

        Args:
            device: Optional torch device to place mask on

        Returns:
            Boolean tensor of shape [vocab_size] where True = token allowed
        """
        import torch

        # Tier 10 is explicitly full vocabulary. The tier definition has no
        # enumerated tokens by design, so cumulative enumeration alone would
        # incorrectly allow only the 397 tokens named by lower tiers.
        if self._tier >= 10:
            return torch.ones(len(self.tokenizer), dtype=torch.bool, device=device)

        # Create mask with all False
        mask = torch.zeros(len(self.tokenizer), dtype=torch.bool)

        # Set allowed tokens to True
        allowed_ids = self._get_allowed_token_ids(self._tier)
        for token_id in allowed_ids:
            if 0 <= token_id < len(mask):
                mask[token_id] = True

        return mask.to(device) if device else mask

    def get_base_tokenizer(self):
        """Get the underlying base tokenizer (for encoding without masking)."""
        return self.tokenizer

    def __repr__(self) -> str:
        return (
            f"MaskedTokenizer(tier={self._tier}, "
            f"vocab_size={self.vocab_size}, "
            f"mask_token={self.mask_token!r})"
        )
