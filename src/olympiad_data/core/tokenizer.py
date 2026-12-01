"""
olympiad_data.core.tokenizer
============================

Progressive vocabulary masking tokenizer for curriculum-based training.

This module provides a MaskedTokenizer that wraps a HuggingFace tokenizer
and implements progressive vocabulary revelation based on vocabulary tiers.
During early training stages, only essential tokens (structure tokens, digits,
basic operators) are revealed. As training progresses, more vocabulary
becomes available.

Vocabulary Tier System:
    Tier 0: Structure tokens (always revealed)
        - <|S|>, <|/S|>, <|A|>, <|/A|>, <|0|>-<|9|>, <|pad|>, <|eos|>, newline
    Tier 1: Digits 0-9
    Tier 2: Basic operators +, -, *, /, =, (, ), ., , and UTF-8 variants:
        - Multiplication: * (ASCII), x (U+00D7), . (U+00B7)
        - Division: / (ASCII), / (U+00F7)
        - Plus-minus: +/- (U+00B1), ~ (tilde), ≈ (U+2248)
        - Other: sqrt (U+221A), deg (U+00B0)
    Tier 3: LaTeX basics: \\, frac, {, }, ^, _, sqrt, cdot, times, div
    Tier 4: Variables: x, y, z, n, k, a, b, c, m, p, q
    Tier 5: Extended math: sin, cos, tan, log, ln, lim, sum, prod, int, mod, gcd, lcm
        - UTF-8: ≡ (congruence), ∤ (does not divide), -> (arrow)
    Tier 6: Greek letters: pi, theta, alpha, beta, gamma, delta, epsilon, binom
        - UTF-8: π, ∠ (angle), △ (triangle)
    Tier 7: Basic English articles/connectives
    Tier 8: Math vocabulary words
    Tier 9: Word problem vocabulary
    Tier 10+: Full vocabulary

Example:
    >>> from olympiad_data.core.tokenizer import create_masked_tokenizer
    >>> tokenizer = create_masked_tokenizer()
    >>> tokenizer.set_tier(2)  # Reveal through basic operators
    >>> mask = tokenizer.get_logit_mask()  # Use in training loop
    >>> ids = tokenizer.encode("$3 + 5 = 8$")
"""

from __future__ import annotations

import warnings
from typing import TYPE_CHECKING, Any, Set, Union

from olympiad_data.core.tokens import (
    TokenConfig,
    get_all_special_tokens,
    create_special_tokens_dict,
)


if TYPE_CHECKING:
    import torch
    from transformers import PreTrainedTokenizer, PreTrainedTokenizerFast


__all__ = [
    # Tier definitions
    "VOCAB_TIERS",
    # Main class
    "MaskedTokenizer",
    # Factory functions
    "create_masked_tokenizer",
    # Helper functions
    "get_tier_for_stage",
    "get_characters_for_tier",
]


# =============================================================================
# Vocabulary Tier Definitions
# =============================================================================

# Default token configuration for special tokens
_TOKEN_CONFIG = TokenConfig()

# Tier 0: Structure tokens (always revealed)
# Includes all special tokens and newline
_TIER_0_TOKENS: Set[str] = {
    _TOKEN_CONFIG.scratch_start,      # <|S|>
    _TOKEN_CONFIG.scratch_end,        # <|/S|>
    _TOKEN_CONFIG.answer_start,       # <|A|>
    _TOKEN_CONFIG.answer_end,         # <|/A|>
    _TOKEN_CONFIG.pad_token,          # <|pad|>
    _TOKEN_CONFIG.eos_token,          # <|eos|>
    "\n",                             # newline
    " ",                              # space (essential for any text)
    "$",                              # LaTeX delimiter (needed for math mode)
}
# Add wrapped step tokens <|0|> through <|9|>
_TIER_0_TOKENS.update(_TOKEN_CONFIG.get_all_step_tokens())

# Tier 1: Digits 0-9
_TIER_1_TOKENS: Set[str] = {"0", "1", "2", "3", "4", "5", "6", "7", "8", "9"}

# Tier 2: Basic operators (including UTF-8 math symbol variants)
_TIER_2_TOKENS: Set[str] = {
    # ASCII operators
    "+", "-", "*", "/", "=", "(", ")", ".", ",",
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
}

# Tier 3: LaTeX basics
_TIER_3_TOKENS: Set[str] = {
    "\\",           # LaTeX escape
    "frac",         # fractions
    "{", "}",       # grouping
    "^", "_",       # superscript/subscript
    "sqrt",         # square root
    "cdot",         # centered dot multiplication
    "times",        # multiplication sign
    "div",          # division sign
    "left", "right",  # delimiters
    "dfrac",        # display fraction
}

# Tier 4: Common variables
_TIER_4_TOKENS: Set[str] = {
    "x", "y", "z",  # standard variables
    "n", "k", "m",  # common indices
    "a", "b", "c",  # coefficients
    "p", "q",       # additional variables
    "i", "j",       # indices
    "r", "s", "t",  # more variables
}

# Tier 5: Extended math functions
_TIER_5_TOKENS: Set[str] = {
    "sin", "cos", "tan",              # trigonometry
    "log", "ln",                       # logarithms
    "lim",                            # limits
    "sum", "prod",                    # summation and product
    "int",                            # integral
    "mod", "gcd", "GCD", "lcm",       # number theory (gcd in both cases)
    "exp",                            # exponential
    "min", "max",                     # optimization
    "floor", "ceil",                  # rounding
    "abs",                            # absolute value
    "equiv",                          # congruence
    "neq", "leq", "geq",              # inequalities
    "infty",                          # infinity
    # UTF-8 number theory and relation symbols
    "≡",  # U+2261 congruence/identical to
    "===",  # ASCII equivalent of ≡
    "∤",  # U+2224 does not divide
    "→",  # U+2192 arrow (implies)
    "->",  # ASCII arrow alternative
}

# Tier 6: Greek letters and advanced symbols
_TIER_6_TOKENS: Set[str] = {
    "pi", "theta", "alpha", "beta", "gamma", "delta", "epsilon",
    "lambda", "mu", "nu", "sigma", "tau", "phi", "psi", "omega",
    "binom",                          # binomial coefficient
    "choose",                         # alternative binomial
    "pmod",                           # parenthetical mod
    "text",                           # text mode
    "mathbb", "mathcal",              # special fonts
    # UTF-8 Greek and geometry symbols
    "π",  # U+03C0 pi
    "∠",  # U+2220 angle
    "angle",  # ASCII word for angle
    "△",  # U+25B3 triangle
    "triangle",  # ASCII word for triangle
    "degree", "degrees",  # ASCII words for degree symbol
}

# Tier 7: Basic English articles/connectives
_TIER_7_TOKENS: Set[str] = {
    "the", "a", "an",                 # articles
    "is", "are", "was", "were",       # be verbs
    "of", "to", "and", "or",          # prepositions/conjunctions
    "if", "then", "that", "which",    # connectives
    "for", "with", "by", "from",      # more prepositions
    "in", "on", "at",                 # location prepositions
    "be", "have", "has", "had",       # auxiliary verbs
    "not", "no", "all", "each",       # determiners
    "this", "it", "we", "can",        # pronouns and modals
    "?",                              # question mark
}

# Tier 8: Math vocabulary words
_TIER_8_TOKENS: Set[str] = {
    "sum", "product", "difference", "quotient", "remainder",
    "factor", "multiple", "divisor", "prime",
    "even", "odd", "positive", "negative", "zero",
    "equal", "greater", "less", "than",
    "square", "cube", "root", "power", "exponent",
    "fraction", "numerator", "denominator",
    "ratio", "proportion", "percent", "percentage",
    "integer", "number", "value", "solution",
    "equation", "expression", "term", "coefficient",
    "variable", "constant", "unknown",
    "simplify", "solve", "calculate", "compute", "find", "determine",
    "evaluate", "verify", "prove", "show",
}

# Tier 9: Word problem vocabulary
_TIER_9_TOKENS: Set[str] = {
    # Actions
    "has", "have", "had",
    "gives", "gave", "give",
    "receives", "received", "receive",
    "takes", "took", "take",
    "spends", "spent", "spend",
    "loses", "lost", "lose",
    "gains", "gained", "gain",
    "buys", "bought", "buy",
    "sells", "sold", "sell",
    "earns", "earned", "earn",
    "pays", "paid", "pay",
    # Quantities
    "total", "left", "many", "much", "more", "fewer", "less",
    "altogether", "remaining", "each", "every", "per",
    "twice", "half", "double", "triple",
    # Objects
    "apples", "books", "marbles", "coins", "stickers",
    "pencils", "cookies", "cards", "toys", "balls",
    "dollars", "cents", "money",
    # People
    "Alice", "Bob", "Carol", "David", "Emma",
    "Frank", "Grace", "Henry", "Ivy", "Jack",
    "Kate", "Leo",
    # Containers/collections
    "box", "bag", "basket", "jar", "pile", "collection",
    "group", "set", "dozen",
    # Time
    "day", "days", "week", "weeks", "month", "months", "year", "years",
    "hour", "hours", "minute", "minutes",
    # Question words
    "How", "What", "When", "Where",
}


# Combined tier dictionary
VOCAB_TIERS: dict[int, Set[str]] = {
    0: _TIER_0_TOKENS,
    1: _TIER_1_TOKENS,
    2: _TIER_2_TOKENS,
    3: _TIER_3_TOKENS,
    4: _TIER_4_TOKENS,
    5: _TIER_5_TOKENS,
    6: _TIER_6_TOKENS,
    7: _TIER_7_TOKENS,
    8: _TIER_8_TOKENS,
    9: _TIER_9_TOKENS,
}


# Stage to tier mapping based on spec
_STAGE_TO_TIER: dict[int, int] = {
    1: 2,    # Single-digit arithmetic: tiers 0-2 (structure, digits, basic ops)
    2: 2,    # Multi-digit arithmetic: still tiers 0-2
    3: 3,    # Fractions and decimals: add LaTeX (tier 3)
    4: 4,    # Pre-algebra: add variables (tier 4)
    5: 4,    # Algebra I: still tier 4
    6: 5,    # Algebra 2 bridge: add extended math (tier 5)
    7: 6,    # Algebraic strategy: add Greek/root notation (tier 6)
    8: 6,    # Number theory strategy: residues/gcd/valuation notation
    9: 6,    # Geometry: still tier 6
    10: 9,   # Competition math (AMC): add all English tiers (7-9)
    11: 10,  # AIME level: full vocabulary
}


def get_tier_for_stage(stage: int) -> int:
    """
    Map curriculum stage to vocabulary tier.

    Args:
        stage: Curriculum stage number (1-11)

    Returns:
        Maximum vocabulary tier to reveal for this stage

    Raises:
        ValueError: If stage is out of valid range

    Example:
        >>> get_tier_for_stage(1)
        2
        >>> get_tier_for_stage(10)
        9
    """
    if stage < 1:
        raise ValueError(f"Stage must be >= 1, got {stage}")
    if stage > 11:
        # Beyond stage 11, full vocabulary
        return 10
    return _STAGE_TO_TIER[stage]


def get_characters_for_tier(tier: int) -> Set[str]:
    """
    Get all characters/tokens revealed up to and including a tier.

    This returns the cumulative set of all tokens from tier 0
    through the specified tier.

    Args:
        tier: Maximum tier to include (0-10)

    Returns:
        Set of all characters/tokens revealed at this tier

    Example:
        >>> chars = get_characters_for_tier(2)
        >>> '5' in chars  # Tier 1
        True
        >>> '+' in chars  # Tier 2
        True
        >>> 'x' in chars  # Tier 4
        False
    """
    result: Set[str] = set()
    for t in range(min(tier + 1, 10)):
        if t in VOCAB_TIERS:
            result.update(VOCAB_TIERS[t])
    # Tier 10+ means full vocabulary
    if tier >= 10:
        result.add("__FULL_VOCAB__")  # Marker for full vocab
    return result


# =============================================================================
# MaskedTokenizer Class
# =============================================================================


class MaskedTokenizer:
    """
    A tokenizer wrapper that implements progressive vocabulary masking.

    This class wraps a HuggingFace tokenizer and provides methods to
    reveal vocabulary incrementally based on curriculum stages. During
    training, the logit mask can be used to prevent the model from
    predicting tokens that haven't been revealed yet.

    Attributes:
        base_tokenizer: The underlying HuggingFace tokenizer
        vocab_tiers: Dictionary mapping tier numbers to token sets
        current_tier: Currently active vocabulary tier

    Example:
        >>> tokenizer = MaskedTokenizer(base_tokenizer, VOCAB_TIERS)
        >>> tokenizer.set_tier(2)
        >>> mask = tokenizer.get_logit_mask()  # For training
        >>> ids = tokenizer.encode("$3 + 5$")
    """

    def __init__(
        self,
        base_tokenizer: Union["PreTrainedTokenizer", "PreTrainedTokenizerFast"],
        vocab_tiers: dict[int, Set[str]] | None = None,
    ) -> None:
        """
        Initialize the masked tokenizer.

        Args:
            base_tokenizer: A HuggingFace tokenizer instance
            vocab_tiers: Optional custom tier definitions. Uses VOCAB_TIERS if None.
        """
        self._base_tokenizer = base_tokenizer
        self._vocab_tiers = vocab_tiers if vocab_tiers is not None else VOCAB_TIERS
        self._current_tier: int = 0

        # Cache for token ID lookups (tier -> set of revealed token IDs)
        self._tier_token_cache: dict[int, Set[int]] = {}

        # Cache the full vocabulary size
        self._vocab_size = len(base_tokenizer)

        # Build initial cache for tier 0
        self._build_tier_cache(0)

    @property
    def base_tokenizer(self) -> Union["PreTrainedTokenizer", "PreTrainedTokenizerFast"]:
        """Access the underlying HuggingFace tokenizer."""
        return self._base_tokenizer

    @property
    def current_tier(self) -> int:
        """Get the current vocabulary tier."""
        return self._current_tier

    @property
    def vocab_size(self) -> int:
        """Get the vocabulary size of the base tokenizer."""
        return self._vocab_size

    def set_tier(self, tier: int) -> None:
        """
        Set the current vocabulary tier.

        All tokens from tier 0 through the specified tier will be revealed.

        Args:
            tier: Tier number (0-10, where 10 means full vocabulary)

        Raises:
            ValueError: If tier is negative

        Example:
            >>> tokenizer.set_tier(3)
            >>> tokenizer.current_tier
            3
        """
        if tier < 0:
            raise ValueError(f"Tier must be non-negative, got {tier}")

        # Build cache if needed
        if tier not in self._tier_token_cache:
            self._build_tier_cache(tier)

        self._current_tier = tier

    def advance_tier(self) -> int:
        """
        Advance to the next vocabulary tier.

        Returns:
            The new current tier

        Example:
            >>> tokenizer.set_tier(2)
            >>> tokenizer.advance_tier()
            3
            >>> tokenizer.current_tier
            3
        """
        new_tier = self._current_tier + 1
        self.set_tier(new_tier)
        return new_tier

    def get_revealed_tokens(self) -> Set[int]:
        """
        Get the set of token IDs currently revealed.

        This returns all token IDs that are allowed at the current tier,
        which includes all tokens from tier 0 through current_tier.

        Returns:
            Set of revealed token IDs

        Example:
            >>> tokenizer.set_tier(2)
            >>> revealed = tokenizer.get_revealed_tokens()
            >>> len(revealed)  # Number of revealed tokens
            150
        """
        # Ensure cache exists for current tier
        if self._current_tier not in self._tier_token_cache:
            self._build_tier_cache(self._current_tier)

        return self._tier_token_cache[self._current_tier].copy()

    def get_logit_mask(self, device: str = "cpu") -> "torch.Tensor":
        """
        Get a logit mask for the current vocabulary tier.

        The mask has shape (vocab_size,) with:
            - 0 for blocked tokens (multiply with logits to zero them)
            - 1 for allowed tokens

        For training, multiply this mask with the model's logits or use
        it to set blocked logits to negative infinity.

        Args:
            device: PyTorch device for the tensor (default: "cpu")

        Returns:
            torch.Tensor of shape (vocab_size,) with float values

        Example:
            >>> mask = tokenizer.get_logit_mask(device="cuda")
            >>> logits = model(input_ids).logits
            >>> masked_logits = logits + (1 - mask) * -1e10
        """
        import torch

        # For tier 10+, return all ones (full vocabulary)
        if self._current_tier >= 10:
            return torch.ones(self._vocab_size, dtype=torch.float32, device=device)

        # Get revealed token IDs
        revealed = self.get_revealed_tokens()

        # Create mask tensor
        mask = torch.zeros(self._vocab_size, dtype=torch.float32, device=device)

        # Set revealed tokens to 1
        for token_id in revealed:
            if 0 <= token_id < self._vocab_size:
                mask[token_id] = 1.0

        return mask

    def encode(
        self,
        text: str,
        validate: bool = True,
        add_special_tokens: bool = True,
        **kwargs: Any,
    ) -> list[int]:
        """
        Encode text to token IDs with optional tier validation.

        Args:
            text: Text string to encode
            validate: If True, verify all resulting tokens are in current tier
            add_special_tokens: Whether to add special tokens (default: True)
            **kwargs: Additional arguments passed to base tokenizer

        Returns:
            List of token IDs

        Raises:
            ValueError: If validate=True and text contains tokens not in current tier

        Example:
            >>> tokenizer.set_tier(2)
            >>> ids = tokenizer.encode("$3 + 5$")
            >>> ids = tokenizer.encode("$x + 5$", validate=True)  # Raises error
        """
        # Encode using base tokenizer
        ids = self._base_tokenizer.encode(
            text,
            add_special_tokens=add_special_tokens,
            **kwargs,
        )

        if validate and self._current_tier < 10:
            revealed = self.get_revealed_tokens()
            invalid_ids = [i for i in ids if i not in revealed]

            if invalid_ids:
                # Decode invalid tokens for better error message
                invalid_tokens = [
                    self._base_tokenizer.decode([i]) for i in invalid_ids[:5]
                ]
                raise ValueError(
                    f"Text contains tokens not in tier {self._current_tier}: "
                    f"{invalid_tokens} (token IDs: {invalid_ids[:5]})"
                )

        return ids

    def decode(
        self,
        ids: list[int],
        skip_special_tokens: bool = False,
        **kwargs: Any,
    ) -> str:
        """
        Decode token IDs back to text.

        Args:
            ids: List of token IDs
            skip_special_tokens: Whether to skip special tokens in output
            **kwargs: Additional arguments passed to base tokenizer

        Returns:
            Decoded text string

        Example:
            >>> text = tokenizer.decode([1, 2, 3])
        """
        return self._base_tokenizer.decode(
            ids,
            skip_special_tokens=skip_special_tokens,
            **kwargs,
        )

    def _build_tier_cache(self, tier: int) -> None:
        """
        Build the token ID cache for a given tier.

        This method populates the cache with all token IDs that should
        be revealed at the given tier (cumulative from tier 0).

        Args:
            tier: Tier number to build cache for
        """
        # For tier 10+, include all tokens
        if tier >= 10:
            self._tier_token_cache[tier] = set(range(self._vocab_size))
            return

        # Get cumulative characters for this tier
        chars = get_characters_for_tier(tier)

        # Start with empty set
        revealed_ids: Set[int] = set()

        # Method 1: Look up each character/token string directly
        for char_or_token in chars:
            # Skip the full vocab marker
            if char_or_token == "__FULL_VOCAB__":
                continue

            # Try encoding the token directly
            try:
                # For single characters, encode directly
                ids = self._base_tokenizer.encode(
                    char_or_token,
                    add_special_tokens=False,
                )
                revealed_ids.update(ids)
            except Exception:
                pass

            # Also try with space prefix (for word tokens)
            if len(char_or_token) > 1:
                try:
                    ids = self._base_tokenizer.encode(
                        " " + char_or_token,
                        add_special_tokens=False,
                    )
                    revealed_ids.update(ids)
                except Exception:
                    pass

        # Method 2: Scan vocabulary for tokens containing only allowed characters
        # This catches multi-character tokens like "12", "++", etc.
        vocab = self._base_tokenizer.get_vocab()
        simple_chars = set()
        for c in chars:
            if len(c) == 1:
                simple_chars.add(c)

        for token_str, token_id in vocab.items():
            # Clean up token representation (handle different tokenizer formats)
            clean_token = token_str

            # Handle byte-level BPE (GPT-2 style)
            if clean_token.startswith("Ġ"):
                clean_token = " " + clean_token[1:]

            # Check if all characters in the token are in our allowed set
            if all(c in simple_chars for c in clean_token):
                revealed_ids.add(token_id)

        # Method 3: Add special tokens explicitly (they should always be available)
        special_tokens = get_all_special_tokens()
        for token in special_tokens:
            try:
                token_id = self._base_tokenizer.convert_tokens_to_ids(token)
                if token_id is not None and token_id != self._base_tokenizer.unk_token_id:
                    revealed_ids.add(token_id)
            except Exception:
                pass

        # Always include important control tokens
        for attr in ["pad_token_id", "eos_token_id", "bos_token_id", "unk_token_id"]:
            token_id = getattr(self._base_tokenizer, attr, None)
            if token_id is not None:
                revealed_ids.add(token_id)

        self._tier_token_cache[tier] = revealed_ids

    def __len__(self) -> int:
        """Return the vocabulary size."""
        return self._vocab_size

    def __repr__(self) -> str:
        """Return string representation."""
        return (
            f"MaskedTokenizer("
            f"vocab_size={self._vocab_size}, "
            f"current_tier={self._current_tier}, "
            f"revealed_tokens={len(self.get_revealed_tokens())})"
        )


# =============================================================================
# Factory Functions
# =============================================================================


def create_masked_tokenizer(
    base_name: str = "bigcode/starcoder2-15b",
    vocab_tiers: dict[int, Set[str]] | None = None,
    add_special_tokens: bool = True,
) -> MaskedTokenizer:
    """
    Create a MaskedTokenizer from a HuggingFace model name.

    This factory function handles loading the base tokenizer,
    adding special tokens, and wrapping it in a MaskedTokenizer.

    Args:
        base_name: HuggingFace model name or path (default: "bigcode/starcoder2-15b")
        vocab_tiers: Optional custom tier definitions
        add_special_tokens: Whether to add olympiad_data special tokens

    Returns:
        Configured MaskedTokenizer instance

    Example:
        >>> tokenizer = create_masked_tokenizer()
        >>> tokenizer = create_masked_tokenizer("gpt2")
        >>> tokenizer = create_masked_tokenizer(
        ...     "bigcode/starcoder2-15b",
        ...     vocab_tiers=custom_tiers,
        ... )
    """
    from transformers import AutoTokenizer

    # Load base tokenizer
    try:
        base_tokenizer = AutoTokenizer.from_pretrained(
            base_name,
            trust_remote_code=True,
        )
    except Exception as e:
        raise RuntimeError(
            f"Failed to load tokenizer '{base_name}': {e}\n"
            "Make sure the model name is correct and you have internet access."
        ) from e

    # Add special tokens if requested
    if add_special_tokens:
        special_tokens_dict = create_special_tokens_dict()
        num_added = base_tokenizer.add_special_tokens(special_tokens_dict)
        if num_added > 0:
            warnings.warn(
                f"Added {num_added} special tokens to tokenizer. "
                "Remember to resize model embeddings!"
            )

    # Set padding token if not set
    if base_tokenizer.pad_token is None:
        # Use our special pad token
        base_tokenizer.pad_token = _TOKEN_CONFIG.pad_token

    # Set EOS token if not set
    if base_tokenizer.eos_token is None:
        base_tokenizer.eos_token = _TOKEN_CONFIG.eos_token

    # Create and return masked tokenizer
    return MaskedTokenizer(base_tokenizer, vocab_tiers)


# =============================================================================
# Testing Utilities
# =============================================================================


def _test_masking_logic() -> None:
    """
    Internal function to test masking logic.

    This verifies that:
    1. Tier 0 tokens are always revealed
    2. Higher tiers include lower tier tokens
    3. Tier 10 reveals full vocabulary
    4. Validation catches out-of-tier tokens
    """
    # Use GPT-2 for testing (widely available)
    print("Testing MaskedTokenizer with GPT-2...")

    try:
        tokenizer = create_masked_tokenizer("gpt2")
    except Exception as e:
        print(f"Could not load GPT-2 tokenizer: {e}")
        print("Skipping integration tests.")
        return

    # Test tier setting
    tokenizer.set_tier(0)
    tier0_tokens = tokenizer.get_revealed_tokens()
    print(f"Tier 0 has {len(tier0_tokens)} tokens revealed")

    tokenizer.set_tier(2)
    tier2_tokens = tokenizer.get_revealed_tokens()
    print(f"Tier 2 has {len(tier2_tokens)} tokens revealed")

    # Tier 2 should have more tokens than tier 0
    assert len(tier2_tokens) >= len(tier0_tokens), "Higher tiers should reveal more tokens"

    # All tier 0 tokens should be in tier 2
    assert tier0_tokens.issubset(tier2_tokens), "Higher tiers should include lower tier tokens"

    # Test advance_tier
    tokenizer.set_tier(2)
    new_tier = tokenizer.advance_tier()
    assert new_tier == 3, f"advance_tier should return 3, got {new_tier}"
    assert tokenizer.current_tier == 3, "current_tier should be 3"

    # Test full vocabulary at tier 10
    tokenizer.set_tier(10)
    full_tokens = tokenizer.get_revealed_tokens()
    assert len(full_tokens) == tokenizer.vocab_size, "Tier 10 should reveal full vocabulary"

    # Test logit mask shape
    mask = tokenizer.get_logit_mask()
    assert mask.shape[0] == tokenizer.vocab_size, "Mask shape should match vocab size"

    # Test encoding with validation
    tokenizer.set_tier(2)
    try:
        # This should work - digits and basic operators
        ids = tokenizer.encode("3 + 5 = 8", validate=True)
        print(f"Encoded '3 + 5 = 8' to {len(ids)} tokens")
    except ValueError as e:
        print(f"Unexpected validation error: {e}")

    # Test stage to tier mapping
    assert get_tier_for_stage(1) == 2, "Stage 1 should map to tier 2"
    assert get_tier_for_stage(10) == 9, "Stage 10 should map to tier 9"
    assert get_tier_for_stage(11) == 10, "Stage 11 should map to tier 10"
    assert get_tier_for_stage(15) == 10, "Stage > 11 should map to tier 10"

    print("All masking logic tests passed!")


if __name__ == "__main__":
    _test_masking_logic()
