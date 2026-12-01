"""
olympiad_data.core.tokens
=========================

Special token definitions and registry for the olympiad_data library.

This module defines all special tokens used in formatted problem output,
including structure tokens (scratch, answer markers), step tokens,
and control tokens (padding, end-of-sequence).

The token system is designed to:
1. Clearly delineate problem structure for model training
2. Support progressive vocabulary revelation (tier system)
3. Be easily extendable for new token types

Token Categories:
    Structure Tokens (Tier 0 - always revealed):
        - <|S|>      scratch_start - marks beginning of reasoning
        - <|/S|>     scratch_end - marks end of reasoning
        - <|A|>      answer_start - marks beginning of answer
        - <|/A|>     answer_end - marks end of answer
        - <|0|>...<|9|>  wrapped step tokens for numbered reasoning

    Control Tokens (Tier 0 - always revealed):
        - <|pad|>    padding token
        - <|eos|>    end of sequence
        - <|mask|>   mask token (used in training)

Example:
    >>> from olympiad_data.core.tokens import TokenConfig, SPECIAL_TOKENS
    >>> config = TokenConfig()
    >>> config.get_step_token(3)
    '<|3|>'
    >>> SPECIAL_TOKENS["scratch_start"]
    '<|S|>'
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import FrozenSet


__all__ = [
    # Configuration
    "TokenConfig",
    # Token dictionaries
    "SPECIAL_TOKENS",
    "STRUCTURE_TOKENS",
    "CONTROL_TOKENS",
    "STEP_TOKENS",
    # Functions
    "get_all_special_tokens",
    "get_tier_0_tokens",
    "is_special_token",
    "is_step_token",
    "parse_step_number",
    # Constants
    "MAX_STEPS",
    "STEP_TOKEN_COUNT",
]


# Maximum number of reasoning steps allowed in a trace.
MAX_STEPS: int = 40

# Number of distinct step marker tokens. Trace formatting wraps these modulo 10.
STEP_TOKEN_COUNT: int = 10


@dataclass(slots=True)
class TokenConfig:
    """
    Configuration for special tokens used in problem formatting.

    This dataclass defines all the special tokens used to structure
    the formatted output. The tokens are designed to be easily
    distinguishable from natural text and LaTeX content.

    Attributes:
        scratch_start: Token marking the beginning of the scratch/reasoning section
        scratch_end: Token marking the end of the scratch/reasoning section
        answer_start: Token marking the beginning of the answer section
        answer_end: Token marking the end of the answer section
        step_prefix: Prefix for step number tokens (e.g., "<|" for "<|0|>")
        step_suffix: Suffix for step number tokens (e.g., "|>" for "<|0|>")
        pad_token: Token used for padding sequences to equal length
        eos_token: Token marking the end of a sequence
        max_steps: Maximum trace length accepted by formatters
        step_token_count: Number of distinct step marker tokens before wrapping

    Example:
        >>> config = TokenConfig()
        >>> config.scratch_start
        '<|S|>'
        >>> config.get_step_token(3)
        '<|3|>'
        >>> config.get_all_step_tokens()[:3]
        ['<|0|>', '<|1|>', '<|2|>']
    """

    scratch_start: str = "<|S|>"
    scratch_end: str = "<|/S|>"
    answer_start: str = "<|A|>"
    answer_end: str = "<|/A|>"
    step_prefix: str = "<|"
    step_suffix: str = "|>"
    pad_token: str = "<|pad|>"
    eos_token: str = "<|eos|>"
    mask_token: str = "<|mask|>"  # Used for training (professor forcing, attention masking)
    max_steps: int = MAX_STEPS
    step_token_count: int = STEP_TOKEN_COUNT

    def get_step_token(self, step_num: int) -> str:
        """
        Generate the wrapped token for a given zero-indexed step number.

        Args:
            step_num: Zero-indexed step number. Values wrap modulo step_token_count.

        Returns:
            The step token string, e.g., "<|3|>" for step 3

        Raises:
            ValueError: If step_num is negative or step_token_count is invalid

        Example:
            >>> config = TokenConfig()
            >>> config.get_step_token(0)
            '<|0|>'
            >>> config.get_step_token(10)
            '<|0|>'
        """
        if step_num < 0:
            raise ValueError(f"Step number must be >= 0, got {step_num}")
        if self.step_token_count < 1:
            raise ValueError(
                f"step_token_count must be >= 1, got {self.step_token_count}"
            )
        return f"{self.step_prefix}{step_num % self.step_token_count}{self.step_suffix}"

    def get_all_step_tokens(self) -> list[str]:
        """
        Get all distinct step tokens.

        Returns:
            List of step tokens in order: ["<|0|>", "<|1|>", ..., "<|9|>"]

        Example:
            >>> config = TokenConfig(step_token_count=3)
            >>> config.get_all_step_tokens()
            ['<|0|>', '<|1|>', '<|2|>']
        """
        return [
            f"{self.step_prefix}{i}{self.step_suffix}"
            for i in range(self.step_token_count)
        ]

    def get_structure_tokens(self) -> list[str]:
        """
        Get all structure tokens (scratch and answer markers).

        Returns:
            List of structure tokens: [scratch_start, scratch_end, answer_start, answer_end]

        Example:
            >>> config = TokenConfig()
            >>> config.get_structure_tokens()
            ['<|S|>', '<|/S|>', '<|A|>', '<|/A|>']
        """
        return [
            self.scratch_start,
            self.scratch_end,
            self.answer_start,
            self.answer_end,
        ]

    def get_control_tokens(self) -> list[str]:
        """
        Get all control tokens (padding, end-of-sequence, mask).

        Returns:
            List of control tokens: [pad_token, eos_token, mask_token]

        Example:
            >>> config = TokenConfig()
            >>> config.get_control_tokens()
            ['<|pad|>', '<|eos|>', '<|mask|>']
        """
        return [self.pad_token, self.eos_token, self.mask_token]

    def get_all_tokens(self) -> list[str]:
        """
        Get all special tokens (structure + control + step).

        Returns:
            List of all special tokens in a consistent order

        Example:
            >>> config = TokenConfig(step_token_count=2)
            >>> tokens = config.get_all_tokens()
            >>> len(tokens)  # 4 structure + 3 control + 2 steps
            9
        """
        return (
            self.get_structure_tokens()
            + self.get_control_tokens()
            + self.get_all_step_tokens()
        )

    def get_token_to_name_mapping(self) -> dict[str, str]:
        """
        Get mapping from token strings to their names.

        Useful for debugging and logging.

        Returns:
            Dictionary mapping token strings to semantic names

        Example:
            >>> config = TokenConfig()
            >>> mapping = config.get_token_to_name_mapping()
            >>> mapping['<|S|>']
            'scratch_start'
        """
        mapping = {
            self.scratch_start: "scratch_start",
            self.scratch_end: "scratch_end",
            self.answer_start: "answer_start",
            self.answer_end: "answer_end",
            self.pad_token: "pad",
            self.eos_token: "eos",
            self.mask_token: "mask",
        }
        for i, token in enumerate(self.get_all_step_tokens()):
            mapping[token] = f"step_{i}"
        return mapping

    def get_name_to_token_mapping(self) -> dict[str, str]:
        """
        Get mapping from token names to their strings.

        Useful for tokenizer registration.

        Returns:
            Dictionary mapping semantic names to token strings

        Example:
            >>> config = TokenConfig()
            >>> mapping = config.get_name_to_token_mapping()
            >>> mapping['scratch_start']
            '<|S|>'
        """
        return {v: k for k, v in self.get_token_to_name_mapping().items()}


# =============================================================================
# Pre-computed Token Sets (using default configuration)
# =============================================================================

# Default configuration instance
_DEFAULT_CONFIG = TokenConfig()

# Structure tokens - mark sections of the formatted output
STRUCTURE_TOKENS: dict[str, str] = {
    "scratch_start": _DEFAULT_CONFIG.scratch_start,
    "scratch_end": _DEFAULT_CONFIG.scratch_end,
    "answer_start": _DEFAULT_CONFIG.answer_start,
    "answer_end": _DEFAULT_CONFIG.answer_end,
}

# Control tokens - padding, sequence markers, and mask
CONTROL_TOKENS: dict[str, str] = {
    "pad": _DEFAULT_CONFIG.pad_token,
    "eos": _DEFAULT_CONFIG.eos_token,
    "mask": _DEFAULT_CONFIG.mask_token,
}

# Step tokens - numbered reasoning step markers
STEP_TOKENS: dict[str, str] = {
    f"step_{i}": _DEFAULT_CONFIG.get_step_token(i)
    for i in range(STEP_TOKEN_COUNT)
}

# Combined dictionary of all special tokens
SPECIAL_TOKENS: dict[str, str] = {
    **STRUCTURE_TOKENS,
    **CONTROL_TOKENS,
    **STEP_TOKENS,
}

# Frozen set of all token strings for fast lookup
_ALL_TOKEN_STRINGS: FrozenSet[str] = frozenset(SPECIAL_TOKENS.values())

# Frozen set of step token strings for fast lookup
_STEP_TOKEN_STRINGS: FrozenSet[str] = frozenset(STEP_TOKENS.values())


# =============================================================================
# Token Utility Functions
# =============================================================================


def get_all_special_tokens(config: TokenConfig | None = None) -> list[str]:
    """
    Get all special tokens as a list.

    Args:
        config: Optional TokenConfig. Uses defaults if None.

    Returns:
        List of all special token strings

    Example:
        >>> tokens = get_all_special_tokens()
        >>> '<|S|>' in tokens
        True
        >>> '<|0|>' in tokens
        True
    """
    cfg = config or _DEFAULT_CONFIG
    return cfg.get_all_tokens()


def get_tier_0_tokens(config: TokenConfig | None = None) -> list[str]:
    """
    Get all Tier 0 tokens (always revealed).

    Tier 0 includes all structure tokens, control tokens, and the
    newline character. These tokens are never masked during
    progressive vocabulary revelation.

    Args:
        config: Optional TokenConfig. Uses defaults if None.

    Returns:
        List of Tier 0 token strings plus newline

    Example:
        >>> tier0 = get_tier_0_tokens()
        >>> '<|S|>' in tier0
        True
        >>> '\\n' in tier0
        True
    """
    cfg = config or _DEFAULT_CONFIG
    tokens = cfg.get_all_tokens()
    # Tier 0 also includes newline
    tokens.append("\n")
    return tokens


def is_special_token(token: str, config: TokenConfig | None = None) -> bool:
    """
    Check if a string is a special token.

    Args:
        token: The string to check
        config: Optional TokenConfig. Uses default lookup if None.

    Returns:
        True if the token is a special token, False otherwise

    Example:
        >>> is_special_token('<|S|>')
        True
        >>> is_special_token('hello')
        False
    """
    if config is None:
        return token in _ALL_TOKEN_STRINGS
    return token in config.get_all_tokens()


def is_step_token(token: str, config: TokenConfig | None = None) -> bool:
    """
    Check if a string is a step token.

    Args:
        token: The string to check
        config: Optional TokenConfig. Uses default lookup if None.

    Returns:
        True if the token is a step token, False otherwise

    Example:
        >>> is_step_token('<|0|>')
        True
        >>> is_step_token('<|S|>')
        False
    """
    if config is None:
        return token in _STEP_TOKEN_STRINGS
    return token in config.get_all_step_tokens()


def parse_step_number(token: str, config: TokenConfig | None = None) -> int | None:
    """
    Parse the step number from a step token.

    Args:
        token: A step token string like "<|3|>"
        config: Optional TokenConfig for prefix/suffix

    Returns:
        The marker digit (0-9 by default), or None if not a valid step token

    Example:
        >>> parse_step_number('<|3|>')
        3
        >>> parse_step_number('<|10|>') is None
        True
        >>> parse_step_number('<|S|>') is None
        True
    """
    cfg = config or _DEFAULT_CONFIG

    if not token.startswith(cfg.step_prefix) or not token.endswith(cfg.step_suffix):
        return None

    # Extract the middle part
    middle = token[len(cfg.step_prefix) : -len(cfg.step_suffix)]

    try:
        num = int(middle)
        if 0 <= num < cfg.step_token_count:
            return num
        return None
    except ValueError:
        return None


def create_special_tokens_dict(config: TokenConfig | None = None) -> dict[str, str]:
    """
    Create a dictionary suitable for tokenizer.add_special_tokens().

    This function generates the format expected by HuggingFace tokenizers
    for adding special tokens.

    Args:
        config: Optional TokenConfig. Uses defaults if None.

    Returns:
        Dictionary with "additional_special_tokens" key containing list of tokens

    Example:
        >>> d = create_special_tokens_dict()
        >>> 'additional_special_tokens' in d
        True
        >>> '<|S|>' in d['additional_special_tokens']
        True
    """
    cfg = config or _DEFAULT_CONFIG
    return {"additional_special_tokens": cfg.get_all_tokens()}


def format_token_table(config: TokenConfig | None = None) -> str:
    """
    Generate a human-readable table of all special tokens.

    Useful for documentation and debugging.

    Args:
        config: Optional TokenConfig. Uses defaults if None.

    Returns:
        A formatted string showing all tokens and their names

    Example:
        >>> print(format_token_table())
        Special Tokens:
          scratch_start: <|S|>
          scratch_end:   <|/S|>
          ...
    """
    cfg = config or _DEFAULT_CONFIG
    mapping = cfg.get_name_to_token_mapping()

    lines = ["Special Tokens:"]

    # Structure tokens
    lines.append("  Structure:")
    for name in ["scratch_start", "scratch_end", "answer_start", "answer_end"]:
        lines.append(f"    {name:15s}: {mapping[name]}")

    # Control tokens
    lines.append("  Control:")
    for name in ["pad", "eos", "mask"]:
        lines.append(f"    {name:15s}: {mapping[name]}")

    # Step tokens (show first and last few)
    lines.append("  Steps:")
    lines.append(f"    step_0:          {mapping['step_0']}")
    lines.append(f"    step_1:          {mapping['step_1']}")
    lines.append("    ...")
    last_step_name = f"step_{cfg.step_token_count - 1}"
    lines.append(f"    {last_step_name}:          {mapping[last_step_name]}")

    return "\n".join(lines)
