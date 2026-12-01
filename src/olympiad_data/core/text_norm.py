"""Text normalization primitives shared by graders, oracles and trace parsers.

Why this module exists
----------------------
Eleven separate call sites in this repo independently wrote
``.replace("−", "-")``. Each handled only U+2212 and none handled the other
dash characters, and one important consumer -- ``training.grading`` -- did not
do it at all.

The consequence, measured 2026-07-25: trace renderers emit U+2212 for negatives
(the notation contract requires one minus glyph), while generator ``answer``
strings come from Python's ``str()`` and carry ASCII '-'. 46 stages in bands
36-84, including 36.9 where the live run was sitting, taught U+2212 throughout
the derivation and then graded against ASCII. A model emitting the glyph it had
just been shown scored zero despite being mathematically correct.

Fold the glyphs in exactly one place so the next consumer cannot miss it.
"""
from __future__ import annotations

__all__ = ["MINUS_VARIANTS", "RENDER_MINUS", "fold_dashes"]

# The single glyph every trace/expression renderer emits for a negative sign
# (U+2212 MINUS SIGN). The one and only place this literal character is
# assigned -- this is the lowest layer both `generators/` and `symbolic/` can
# import without a layering inversion -- see generators/trace_notation.py and
# core/symbol_spin.py, which both re-export this name unchanged for their
# existing importers. `tests/generators/test_minus_glyph_single_definition.py`
# fails the build if a second module-level assignment of this character shows
# up anywhere else in src/.
RENDER_MINUS: str = "−"

# Every character that means "minus" in text we ingest. RENDER_MINUS is the
# one the trace renderers emit; the en/em dashes turn up in prose-derived
# surfaces and in copy-pasted problem statements; U+FF0D is the fullwidth
# form.
MINUS_VARIANTS: tuple[str, ...] = (
    RENDER_MINUS,  # MINUS SIGN
    "–",  # EN DASH
    "—",  # EM DASH
    "‒",  # FIGURE DASH
    "―",  # HORIZONTAL BAR
    "－",  # FULLWIDTH HYPHEN-MINUS
)


def fold_dashes(text: str) -> str:
    """Map every Unicode minus/dash variant onto ASCII '-'.

    Folds the glyph only. It does not strip the sign, so ``-7`` and ``7`` stay
    distinct, and it does not touch an ASCII hyphen already present.
    """
    for dash in MINUS_VARIANTS:
        text = text.replace(dash, "-")
    return text
