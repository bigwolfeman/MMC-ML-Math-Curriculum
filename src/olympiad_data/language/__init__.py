"""
Language module for olympiad_data.

This module provides word spinning capabilities for generating diverse
mathematical problem text. It includes:

- WordSpinner: Engine for replacing {{SLOT}} markers with phrase variants
- Phrase Banks: Comprehensive collections of synonymous phrases

Word Spinning:
    Word spinning replaces template markers like {{COMPUTE_QUERY}} with
    randomly selected phrase variants ("Calculate", "What is", "Find", etc.).
    This creates NLP robustness by exposing models to varied phrasings of
    the same mathematical concept.

Diversity Tracking:
    The spinner tracks usage of each variant and biases selection toward
    less-used options, ensuring diverse output across many generations.
    Call reset_usage() at epoch boundaries to reset tracking.

Thread Safety:
    WordSpinner is thread-safe and can be used from multiple threads.

Example:
    >>> from olympiad_data.language import WordSpinner, PHRASE_BANKS
    >>>
    >>> spinner = WordSpinner(PHRASE_BANKS)
    >>> text = spinner.spin("{{COMPUTE_QUERY}} $3 + 5$?")
    >>> print(text)
    'Calculate $3 + 5$?'
    >>>
    >>> # Check diversity stats
    >>> stats = spinner.get_stats()
    >>> print(stats.diversity_scores)

Phrase Bank Categories:
    - Query banks: COMPUTE_QUERY, SOLVE_QUERY, FIND_QUERY, etc.
    - Operation banks: ADD, SUBTRACT, MULTIPLY, DIVIDE, etc.
    - Transition banks: THEREFORE, SINCE, OBSERVE, BY_THEOREM, etc.
    - Context banks: PERSON, ITEM_COUNTABLE, ACTION_GIVE, CONTAINER, etc.

See Also:
    - olympiad_data.language.spinner: WordSpinner implementation
    - olympiad_data.language.banks: Phrase bank definitions
"""

from .spinner import WordSpinner, SpinnerStats, SpinResult

from .banks import (
    # Combined banks
    PHRASE_BANKS,
    get_all_banks,
    # Query banks
    COMPUTE_QUERY,
    COMPUTE_EQUALS_QUERY,
    COMPUTE_EQUALS_COMPLEMENT,
    SOLVE_QUERY,
    SOLVE_MAKES_QUERY,
    SOLVE_MAKES_COMPLEMENT,
    SOLVE_HOLDS_QUERY,
    SOLVE_HOLDS_COMPLEMENT,
    FIND_QUERY,
    SIMPLIFY_QUERY,
    FACTOR_QUERY,
    PROVE_QUERY,
    COMPARE_QUERY,
    COUNT_QUERY,
    REDUCE_QUERY,
    CONVERT_QUERY,
    FORMAT_QUERY,
    SOLVE_FOR,
    SOLVE_INEQUALITY_QUERY,
    SLOPE_THROUGH_QUERY,
    POINT_PAIR_CONNECTOR,
    SLOPE_INTERCEPT_QUERY,
    SLOPE_INTERCEPT_TARGET,
    LINE_EQUATION_QUERY,
    POINT_SLOPE_CONNECTOR,
    SLOPE_GIVEN,
    RELATION_QUERY,
    RELATION_OPTIONS,
    DOMAIN_QUERY,
    INVERSE_QUERY,
    GEOMETRY_FIND_QUERY,
    GEOMETRY_DETERMINE_QUERY,
    GEOMETRY_RECOVER_QUERY,
    QUERY_BANKS,
    # Operation banks
    ADD,
    SUBTRACT,
    MULTIPLY,
    DIVIDE,
    EQUALS,
    SQUARE,
    CUBE,
    POWER,
    ROOT,
    NEGATE,
    OPERATION_BANKS,
    # Transition banks
    THEREFORE,
    SINCE,
    OBSERVE,
    BY_THEOREM,
    BY_DEFINITION,
    LET,
    SUPPOSE,
    CONSIDER,
    CONCLUDE,
    STEP_INTRO,
    TRANSITION_BANKS,
    # Context banks
    PERSON,
    ITEM_COUNTABLE,
    ITEM_UNCOUNTABLE,
    ACTION_GIVE,
    ACTION_RECEIVE,
    ACTION_LOSE,
    ACTION_BUY,
    ACTION_SELL,
    CONTAINER,
    LOCATION,
    TIME_UNIT,
    CONTEXT_BANKS,
)

__all__ = [
    # Core classes
    "WordSpinner",
    "SpinnerStats",
    "SpinResult",
    # Combined banks
    "PHRASE_BANKS",
    "get_all_banks",
    # Query banks
    "COMPUTE_QUERY",
    "COMPUTE_EQUALS_QUERY",
    "COMPUTE_EQUALS_COMPLEMENT",
    "SOLVE_QUERY",
    "SOLVE_MAKES_QUERY",
    "SOLVE_MAKES_COMPLEMENT",
    "SOLVE_HOLDS_QUERY",
    "SOLVE_HOLDS_COMPLEMENT",
    "FIND_QUERY",
    "SIMPLIFY_QUERY",
    "FACTOR_QUERY",
    "PROVE_QUERY",
    "COMPARE_QUERY",
    "COUNT_QUERY",
    "REDUCE_QUERY",
    "CONVERT_QUERY",
    "FORMAT_QUERY",
    "SOLVE_FOR",
    "SOLVE_INEQUALITY_QUERY",
    "SLOPE_THROUGH_QUERY",
    "POINT_PAIR_CONNECTOR",
    "SLOPE_INTERCEPT_QUERY",
    "SLOPE_INTERCEPT_TARGET",
    "LINE_EQUATION_QUERY",
    "POINT_SLOPE_CONNECTOR",
    "SLOPE_GIVEN",
    "RELATION_QUERY",
    "RELATION_OPTIONS",
    "DOMAIN_QUERY",
    "INVERSE_QUERY",
    "GEOMETRY_FIND_QUERY",
    "GEOMETRY_DETERMINE_QUERY",
    "GEOMETRY_RECOVER_QUERY",
    "QUERY_BANKS",
    # Operation banks
    "ADD",
    "SUBTRACT",
    "MULTIPLY",
    "DIVIDE",
    "EQUALS",
    "SQUARE",
    "CUBE",
    "POWER",
    "ROOT",
    "NEGATE",
    "OPERATION_BANKS",
    # Transition banks
    "THEREFORE",
    "SINCE",
    "OBSERVE",
    "BY_THEOREM",
    "BY_DEFINITION",
    "LET",
    "SUPPOSE",
    "CONSIDER",
    "CONCLUDE",
    "STEP_INTRO",
    "TRANSITION_BANKS",
    # Context banks
    "PERSON",
    "ITEM_COUNTABLE",
    "ITEM_UNCOUNTABLE",
    "ACTION_GIVE",
    "ACTION_RECEIVE",
    "ACTION_LOSE",
    "ACTION_BUY",
    "ACTION_SELL",
    "CONTAINER",
    "LOCATION",
    "TIME_UNIT",
    "CONTEXT_BANKS",
]


def create_spinner(
    additional_banks: dict = None,
    seed: int = None,
    strict: bool = False,
) -> WordSpinner:
    """
    Convenience function to create a WordSpinner with default phrase banks.

    Args:
        additional_banks: Extra phrase banks to merge with defaults.
        seed: Random seed for reproducibility.
        strict: If True, raise KeyError for unknown slots.

    Returns:
        Configured WordSpinner instance.

    Example:
        >>> spinner = create_spinner(seed=42)
        >>> spinner.spin("{{COMPUTE_QUERY}} $2 + 2$?")
        'Evaluate $2 + 2$?'
    """
    banks = dict(PHRASE_BANKS)
    if additional_banks:
        banks.update(additional_banks)
    return WordSpinner(banks, seed=seed, strict=strict)


# Add convenience function to exports
__all__.append("create_spinner")
