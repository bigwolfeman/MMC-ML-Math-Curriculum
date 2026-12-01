"""`lexpr` reads π as the constant and ∛ as a cube root (W2C, 2026-09-28).

π (U+03C0) lies inside the Greek letter class α-ω, and the tokenizer tried the
letter branch first, so `2×π` read as 2 times a symbol π and never equalled a
program's `2*pi`. `∛` had no token at all. Both excluded every 6.13.4 formula
with π or a cube root.
"""
import sympy as sp

from olympiad_data.tool_records import comparator as C


def _same(guess: str, printed: str) -> bool:
    return C.same(C.read_guess(guess, "lexpr", None), C.read_stdout(printed, "lexpr"), "lexpr")


def test_pi_is_the_constant():
    assert _same("2×π", "2*pi")
    assert C.read_guess("π", "lexpr", None) == sp.pi


def test_pi_next_to_a_letter_is_a_product_with_the_constant():
    r = sp.Symbol("r")
    assert C.read_guess("2πr", "lexpr", None) == 2 * sp.pi * r


def test_greek_neighbours_of_pi_stay_letters():
    for ch in "ορω":  # U+03BF, U+03C1 and U+03C9: π's neighbours in the class
        assert C.read_guess(f"2{ch}", "lexpr", None) == 2 * sp.Symbol(ch)


def test_cube_root_reads_and_compares():
    p = sp.Symbol("p")
    printed = str(sp.cbrt(p / (sp.Rational(4, 3) * sp.pi)))
    assert _same("∛(p/(4/3×π))", printed)
    assert _same("∛p", str(sp.cbrt(p)))
    assert not _same("∛p", str(sp.sqrt(p)))


def test_cube_root_needs_an_operand():
    try:
        C.read_guess("∛+2", "lexpr", None)
    except C.ValueError_ as exc:
        assert "∛" in str(exc)
    else:
        raise AssertionError("a bare ∛ was read")
