"""A negative answer must grade the same whether written '-24' or '−24'.

Background (measured 2026-07-25): trace renderers emit U+2212 MINUS SIGN for
negatives, because the notation contract in ``generators/CLAUDE.md`` requires a
single minus glyph. Generator ``answer`` strings, by contrast, come from
Python's ``str()`` and therefore carry ASCII '-'. 46 stages in bands 36-84 --
including 36.9, where the live run was sitting -- showed the model U+2212
throughout the derivation and then graded it against ASCII.

A model that emitted the glyph it had just been taught scored zero on those
items despite being mathematically correct. The two characters are the same
mathematical symbol, so this was a comparator bug depressing measured accuracy,
not a real error rate.
"""
from __future__ import annotations

import pytest

from olympiad_data.training.grading import normalize_answer

# (ascii, unicode) pairs that must compare equal after normalization.
EQUIVALENT = [
    ("-24", "−24"),
    ("-3/4", "−3/4"),
    ("-1", "−" "1"),
    ("2,-1", "2,−1"),
    ("-2,-1", "−2,−1"),
    ("-0.5", "−0.5"),
]


@pytest.mark.parametrize("ascii_form,unicode_form", EQUIVALENT)
def test_minus_glyph_variants_normalize_together(ascii_form, unicode_form):
    assert normalize_answer(ascii_form) == normalize_answer(unicode_form)


@pytest.mark.parametrize("dash", ["−", "–", "—", "‒", "―", "－"])
def test_all_dash_variants_fold_to_ascii(dash):
    assert normalize_answer(f"{dash}7") == "-7"


def test_normalization_does_not_erase_the_sign():
    """Folding glyphs must not make -7 and 7 compare equal."""
    assert normalize_answer("−7") != normalize_answer("7")
    assert normalize_answer("−7") == "-7"


def test_hyphen_inside_a_word_answer_is_untouched():
    """Only the glyph is unified; a hyphenated token keeps its shape."""
    assert normalize_answer("well-defined") == "well-defined"
    assert normalize_answer("well−defined") == "well-defined"
