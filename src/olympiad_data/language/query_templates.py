"""Question-template builders for the two-part (complement-taking) query banks.

Why this module exists
----------------------
``language/banks/queries.py`` splits every prefix bank into a complement-FREE
half (``SOLVE_QUERY``, ``COMPUTE_QUERY``) and complement-TAKING halves that
must be spliced together with their own complement bank::

    "{{SOLVE_HOLDS_QUERY}} $3x + 7 = 22$ {{SOLVE_HOLDS_COMPLEMENT}}?"
    -> "For what value does $3x + 7 = 22$ hold?"

Getting that pairing wrong is exactly the D-19 defect (a complement-taking
entry rendered with no complement). Writing the marker pairs out by hand at
every call site is how such a bank drifts, so the pairing lives here once and
call sites ask for *phrasings of a question*, not for markers.

Contract these builders keep
----------------------------
* **Question text only.** These return ``question_template`` strings. Trace
  lines are a canonical symbolic DSL and are never spun (CLAUDE.md,
  "Natural Language vs Trace DSL Rule").
* **Information-preserving.** Every variant states the same givens in the same
  numerals; only the wording moves. The pretraining contract requires the
  question to fix the trace SHAPE, so a phrasing variant may not add, drop or
  reorder any datum.
* **Interrogative variants terminate with "?".** Both banks carry interrogative
  entries ("What value satisfies", "What is"), so a variant ending in "." would
  render a question punctuated as a statement.

Usage (the draw must be the LAST rng event in ``generate()`` so the numerals
are bit-identical whichever phrasing wins)::

    from olympiad_data.generators.geometry.strategy_common import spin_question
    from olympiad_data.language.query_templates import solve_phrasings

    question_template=spin_question(rng, *solve_phrasings(f"${equation}$"))
"""

from __future__ import annotations

from typing import Tuple

__all__ = [
    "solve_phrasings",
    "compute_phrasings",
    "slots_in",
]


def solve_phrasings(subject: str) -> Tuple[str, ...]:
    """Templates for "solve <subject>", one per SOLVE_* bank family.

    Args:
        subject: The already-interpolated object of the question, including its
            own math delimiters, e.g. ``"$3x + 7 = 22$"`` or
            ``"$f(y) = {...}$, $f(y) = 3$"``. No trailing punctuation.

    Returns:
        Three templates. Drawn uniformly they multiply the bank sizes:
        12 + 4x4 + 4x4 = 44 distinct wordings.
    """
    return (
        f"{{{{SOLVE_QUERY}}}} {subject}?",
        f"{{{{SOLVE_MAKES_QUERY}}}} {subject} {{{{SOLVE_MAKES_COMPLEMENT}}}}?",
        f"{{{{SOLVE_HOLDS_QUERY}}}} {subject} {{{{SOLVE_HOLDS_COMPLEMENT}}}}?",
    )


def compute_phrasings(subject: str) -> Tuple[str, ...]:
    """Templates for "evaluate <subject>".

    Args:
        subject: The already-interpolated expression, including math
            delimiters, e.g. ``"$(38 - 31) \\mod 25$"``. No trailing
            punctuation.

    Returns:
        Two templates: 12 + 4x4 = 28 distinct wordings.
    """
    return (
        f"{{{{COMPUTE_QUERY}}}} {subject}?",
        f"{{{{COMPUTE_EQUALS_QUERY}}}} {subject} {{{{COMPUTE_EQUALS_COMPLEMENT}}}}?",
    )


def slots_in(template: str) -> dict:
    """The ``spin_slots`` mapping for a template built above.

    ``spin_slots`` is metadata only -- ``WordSpinner`` resolves markers against
    ``PHRASE_BANKS`` and never reads it -- but generators declare it, audit
    harnesses read it, and a stale one is a misleading record. Since the
    template is now chosen at draw time, derive it rather than hardcode it.
    """
    import re

    return {name: name for name in re.findall(r"\{\{(\w+)\}\}", template)}
