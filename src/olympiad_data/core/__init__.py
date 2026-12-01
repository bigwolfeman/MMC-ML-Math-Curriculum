"""
olympiad_data.core
==================

Core module for the olympiad_data library.

This module provides the foundational data types, token definitions,
and formatting utilities for the problem generation pipeline.

Pipeline Flow:
    Problem -> SpunProblem -> FormattedProblem -> TokenizedProblem

Exports:
    Data Types:
        - Domain: Mathematical domain enumeration
        - ReasoningStep: Immutable reasoning step
        - Problem: Problem before word spinning
        - SpunProblem: Problem after word spinning
        - FormattedProblem: Formatted problem ready for tokenization
        - TokenizedProblem: Fully tokenized problem
        - GenerationStats: Statistics for generation sessions
        - VerificationResult: Result of problem verification
        - StepVerification: Result of step verification
        - ProblemMetadata: Extended problem metadata

    Tokens:
        - TokenConfig: Special token configuration
        - SPECIAL_TOKENS: Dictionary of all special tokens
        - STRUCTURE_TOKENS: Structure marker tokens
        - CONTROL_TOKENS: Control tokens (pad, eos)
        - STEP_TOKENS: Step number tokens
        - MAX_STEPS: Maximum supported steps
        - STEP_TOKEN_COUNT: Distinct wrapped step marker tokens

    Formatting:
        - ProblemFormatter: Problem formatting utility
        - create_training_mask: Training mask generator

Example:
    >>> from olympiad_data.core import (
    ...     Domain,
    ...     Problem,
    ...     ReasoningStep,
    ...     SpunProblem,
    ...     ProblemFormatter,
    ...     TokenConfig,
    ...     SPECIAL_TOKENS,
    ... )
    >>> step = ReasoningStep(content="$7 + 5 = 12$")
    >>> problem = Problem(
    ...     question_template="{{COMPUTE_QUERY}} $7 + 5$?",
    ...     steps=(step,),
    ...     answer="12",
    ...     stage=1,
    ...     domain=Domain.ARITHMETIC,
    ...     problem_type="addition",
    ...     difficulty=0.3,
    ... )
"""

# Constants
from olympiad_data.core.constants import (
    DEFAULT_GENERATION_DIFFICULTY,
    normalize_generation_difficulty,
)

# Data types
from olympiad_data.core.types import (
    Domain,
    ReasoningStep,
    Problem,
    SpunProblem,
    FormattedProblem,
    TokenizedProblem,
    GenerationStats,
    VerificationResult,
    StepVerification,
    ProblemMetadata,
)

# Tokens
from olympiad_data.core.tokens import (
    TokenConfig,
    SPECIAL_TOKENS,
    STRUCTURE_TOKENS,
    CONTROL_TOKENS,
    STEP_TOKENS,
    MAX_STEPS,
    STEP_TOKEN_COUNT,
    get_all_special_tokens,
    get_tier_0_tokens,
    is_special_token,
    is_step_token,
    parse_step_number,
)

# Formatting
from olympiad_data.core.formatter import (
    ProblemFormatter,
    create_training_mask,
)

# Tokenizer
from olympiad_data.core.tokenizer import (
    VOCAB_TIERS,
    MaskedTokenizer,
    create_masked_tokenizer,
    get_tier_for_stage,
    get_characters_for_tier,
)

# Digit formatting
from olympiad_data.core.digit_format import (
    to_pipe_format,
    to_comma_format,
    format_answer,
    format_number_dual,
    format_expression_dual,
    format_latex_dual,
    count_digits,
    get_digit_range,
    set_scratch_bars,
    get_scratch_bars,
)

# Symbol constants (fixed UTF-8 symbols for scratchpad)
from olympiad_data.core.symbol_spin import (
    SCRATCH_TIMES,
    SCRATCH_DIV,
    SCRATCH_MINUS,
    SCRATCH_PLUS,
    SCRATCH_EQUALS,
    SCRATCH_ARROW,
    # Number theory / algebra
    SCRATCH_GCD,
    SCRATCH_LCM,
    SCRATCH_MOD,
    SCRATCH_EQUIV,
    SCRATCH_NMID,
    SCRATCH_MID,
    # Geometry
    SCRATCH_DEGREE,
    SCRATCH_ANGLE,
    SCRATCH_PI,
    SCRATCH_TRIANGLE,
)

__all__ = [
    # Data types
    "Domain",
    "ReasoningStep",
    "Problem",
    "SpunProblem",
    "FormattedProblem",
    "TokenizedProblem",
    "GenerationStats",
    "VerificationResult",
    "StepVerification",
    "ProblemMetadata",
    # Tokens
    "TokenConfig",
    "SPECIAL_TOKENS",
    "STRUCTURE_TOKENS",
    "CONTROL_TOKENS",
    "STEP_TOKENS",
    "MAX_STEPS",
    "STEP_TOKEN_COUNT",
    "get_all_special_tokens",
    "get_tier_0_tokens",
    "is_special_token",
    "is_step_token",
    "parse_step_number",
    # Formatting
    "ProblemFormatter",
    "create_training_mask",
    # Tokenizer
    "VOCAB_TIERS",
    "MaskedTokenizer",
    "create_masked_tokenizer",
    "get_tier_for_stage",
    "get_characters_for_tier",
    # Digit formatting
    "to_pipe_format",
    "to_comma_format",
    "format_answer",
    "format_number_dual",
    "format_expression_dual",
    "format_latex_dual",
    "count_digits",
    "get_digit_range",
    "set_scratch_bars",
    "get_scratch_bars",
    # Scratchpad symbols (fixed UTF-8)
    "SCRATCH_TIMES",
    "SCRATCH_DIV",
    "SCRATCH_MINUS",
    "SCRATCH_PLUS",
    "SCRATCH_EQUALS",
    "SCRATCH_ARROW",
    # Number theory / algebra
    "SCRATCH_GCD",
    "SCRATCH_LCM",
    "SCRATCH_MOD",
    "SCRATCH_EQUIV",
    "SCRATCH_NMID",
    "SCRATCH_MID",
    # Geometry
    "SCRATCH_DEGREE",
    "SCRATCH_ANGLE",
    "SCRATCH_PI",
    "SCRATCH_TRIANGLE",
]
