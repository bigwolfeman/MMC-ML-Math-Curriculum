"""
Phrase banks for word spinning.

This module provides comprehensive phrase banks for generating varied
mathematical problem text. Banks are organized by category:

- queries: Ways to ask for computation, solving, etc.
- operations: Arithmetic and algebraic operation phrases
- transitions: Reasoning connectives and justifications
- contexts: Word problem elements (names, items, actions)

Usage:
    from olympiad_data.language.banks import PHRASE_BANKS

    # Or import specific banks:
    from olympiad_data.language.banks import COMPUTE_QUERY, PERSON
"""

from typing import Dict, List

from .queries import (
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
    GIVEN_IF,
    IN_TRIANGLE_ABC,
    QUERY_BANKS,
)

from .operations import (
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
)

from .transitions import (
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
)

from .contexts import (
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
    "GIVEN_IF",
    "IN_TRIANGLE_ABC",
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
    # Combined
    "PHRASE_BANKS",
    "get_all_banks",
]


def get_all_banks() -> Dict[str, List[str]]:
    """
    Get all phrase banks combined into a single dictionary.

    Returns:
        Dictionary mapping slot names to lists of phrase variants.
    """
    all_banks: Dict[str, List[str]] = {}
    all_banks.update(QUERY_BANKS)
    all_banks.update(OPERATION_BANKS)
    all_banks.update(TRANSITION_BANKS)
    all_banks.update(CONTEXT_BANKS)
    return all_banks


# Pre-computed combined phrase banks for convenience
PHRASE_BANKS: Dict[str, List[str]] = get_all_banks()
