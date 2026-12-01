"""normalize_answer must fold thousands separators without merging list elements.

It used to delete every comma, so `[1,23,4]` and `[12,3,4]` normalized to the
same string and a wrong list answer scored as correct in gen_em.
"""
import pytest

from olympiad_data.training.grading import normalize_answer


@pytest.mark.parametrize(
    "a, b",
    [
        ("[1,23,4]", "[12,3,4]"),
        ("(1,23)", "(12,3)"),
        ("{1,23}", "{12,3}"),
        ("[1,234]", "[12,34]"),
        ("x=-2,2", "x=-22"),
    ],
)
def test_different_elements_stay_different(a, b):
    assert normalize_answer(a) != normalize_answer(b)


@pytest.mark.parametrize(
    "a, b",
    [
        ("1,234", "1234"),
        ("1,234,567", "1234567"),
        ("−1,234", "-1234"),
        ("2,052.13", "2052.13"),
        ("x = 12,000", "x = 12000"),
        ("[1, 2, 3]", "[1,2,3]"),
        ("(3, −4)", "(3,-4)"),
    ],
)
def test_same_value_still_matches(a, b):
    assert normalize_answer(a) == normalize_answer(b)
