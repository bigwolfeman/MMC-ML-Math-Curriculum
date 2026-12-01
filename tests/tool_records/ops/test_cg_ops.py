"""S3-CG (Spec 03 T-303, T-304): the restated modulus, the declared swap letter,
and the ops they unblock (`inverse_function`, `bezout_family`; `power_rule`
was retired by W-LIBFIRST, DESIGN-GUIDE N-171) on real draws, with a near miss
beside each positive. The `power` comparator type stays: the N-42 test below
checks that it refuses a value print of a power.

Real draws come from the training path (`tool_records.draw.Drawer`) and are
judged the way admission judges them (`op_draws.judge_every_variant`: static
checks, sandbox run, `judge_python`, `judge_response`, every variant).
"""
from __future__ import annotations

import pytest

from olympiad_data.tool_records import comparator as C
from olympiad_data.tool_records import emit as E
from olympiad_data.tool_records import lane_spec as LS
from olympiad_data.tool_records.ops import compile as OC
from olympiad_data.tool_records.ops import registry as R
from olympiad_data.tool_records.pyexec import PyExecutor

from op_draws import judge_every_variant, op_lane

RESIDUES = ("type: set", "read: no inverse => EmptySet", "read: no solution => EmptySet", "read: {$0} => {$0}",
            "read: $0 => {$0}")
SQUARE_ROOTS = ("type: set", "type: no solution => label", "read: {$0} => {$0}", "read: $0 => {$0}",  # W-OPFIX
                "op: search('quadratic residue modulo', q) => square_roots_mod(m1, n5)",
                "op: search('^Find every', q) => square_roots_mod(m2, n3)", "op: square_roots_mod(m1, n3)")
INVERSE = ("declare: functions=f letters=w", "type: expr", "read: f⁻¹(x) = $0 => $0", "read: f⁻¹(y) = $0 => $0",
           "read: f⁻¹(z) = $0 => $0", "op: search('[$]f⁻¹', q) => inverse_function(m2)", "op: inverse_function(m1)")
FAMILY = ("read: no integer solutions => set()", "op: bezout_family(m1)")

# (stage, lane, lane lines, seeds): real draws of seeds 1-400 (ignored/spec03/s3-cg/cg_draws.py counts every seed)
CASES = [
    ("16.1", "legendre_lite_nonresidue", SQUARE_ROOTS, (6, 10, 20, 26)),  # `{3, 10} mod 13`
    ("16.1", "square_obstruction", SQUARE_ROOTS, (1, 2, 3, 46)),
    ("6.14.2", "func_inverse_linear", INVERSE, (1, 2, 3, 10)),  # 3 and 10 write `$f⁻¹(y)$` first: the op reads m2
    ("6.14.3", "func_inverse_rational_general", INVERSE, (2, 14, 19, 28)),
    ("6.14.3", "func_inverse_rational_zero_num_shift", INVERSE, (1, 3, 4, 8)),
    ("6.14.3", "func_inverse_rational_zero_den_shift", INVERSE, (7, 13, 16, 23)),
    ("8.6", "integer_family", FAMILY, (2, 6, 10, 14)),
    ("8.6", "no_solution", FAMILY, (1, 3, 4, 8)),
    ("8.6", "zero_rhs_family", FAMILY, (9, 11, 12, 17)),
]


@pytest.fixture(scope="module")
def drawer():
    from olympiad_data.tool_records.draw import Drawer

    return Drawer(1.0)


@pytest.fixture(scope="module")
def ex():
    with PyExecutor(2) as x:
        yield x


@pytest.mark.parametrize("case", CASES, ids=[f"{c[0]}-{c[1]}" for c in CASES])
def test_every_variant_is_admitted_on_real_draws(drawer, ex, case):
    stage, lane_name, lines, seeds = case
    for j in judge_every_variant(drawer, ex, op_lane(stage, lane_name, *lines), stage, lane_name, seeds):
        assert j.admitted, (j.seed, j.question, j.answer, j.variants)


def test_the_value_is_not_the_power_on_real_draws(drawer, ex):
    """N-42: `evaluate` prints 14641 for `11^{4}`; under the form-sensitive type every draw is refused."""
    lane = op_lane("6.9.4", "power_of_power", "type: power", "op: evaluate(m1)")
    for j in judge_every_variant(drawer, ex, lane, "6.9.4", "power_of_power", (1, 3, 4, 8)):
        assert [code for _, code, _ in j.variants] == ["answer_form_mismatch"], (j.seed, j.variants)


# ---------------------------------------------------------------- the restated modulus (16.1)

Q16 = "Solve $x^2 \\equiv 9 \\pmod{13}$, or show it has no solution."


def test_a_restated_modulus_reads_through_a_line_that_holds_the_op_modulus():
    lane = op_lane("16.1", "t", *SQUARE_ROOTS)
    assert OC.outcome_typing(lane, Q16, LS.VALUE_OUTCOME, "{3, 10} mod 13") == ("set", "{$0} mod 13 => {$0}")
    assert OC.outcome_typing(lane, Q16, LS.VALUE_OUTCOME, "{3, 10}") == ("set", "{$0} => {$0}")


@pytest.mark.parametrize("guess", ["{3, 10} mod 12", "{3, 10} mod 1,300", "{3, 10} mod m", "{3, 10} modulo 13"])
def test_another_suffix_does_not_read(guess):
    """Only the op's own modulus after `mod` is dropped: another value or word falls to the lane's lines and is refused."""
    lane = op_lane("16.1", "t", *SQUARE_ROOTS)
    typ, read = OC.outcome_typing(lane, Q16, LS.VALUE_OUTCOME, guess)
    assert read == "$0 => {$0}"
    with pytest.raises(C.ValueError_):
        C.read_guess(guess, typ, read)


def test_the_restated_read_does_not_apply_under_another_type():
    lane = op_lane("16.1", "t", "type: tuple", "read: {$1} mod $2 => ({$1}, $2)", "op: square_roots_mod(m1, n3)")
    assert OC.outcome_typing(lane, Q16, LS.VALUE_OUTCOME, "{3, 10} mod 13") == ("tuple", "{$1} mod $2 => ({$1}, $2)")


def test_restates_names_a_parameter():
    with pytest.raises(ValueError, match="restates"):
        R.register(lambda: R.Op("bad_restate", (("m", R.T("Int")),), R.T("Int"), (R.Emitter("m", lambda m: R.Prog((), m.py)),),
                                "int", "asked by `x`", ("x",), restates=(("mod", "n"),)))


# ---------------------------------------------------------------- the declared letter (6.14)

Q614 = "Swap variables, isolate the input, and invert $f(x) = 2x − 6$."


@pytest.mark.parametrize("text, value", [("letters=w", ("w",)), ("letters=w,u", ("w", "u")), ("functions=f letters=w", ("w",))])
def test_declare_letters_parses(text, value):
    assert LS.parse_declare(text)["letters"] == value


@pytest.mark.parametrize("text", ["letters=", "letters=ww", "letters=w,w", "letters=π", "letters=w1", "letters=w letters=u"])
def test_declare_letters_refuses_what_is_not_distinct_one_letter_names(text):
    with pytest.raises(LS.OpLineError):
        LS.parse_declare(text)


def test_a_declared_letter_passes_l93_and_only_it():
    lane = op_lane("6.14.2", "t", "declare: functions=f letters=w", "op: inverse_function(m1)")
    for c in OC.fill_variants(lane, Q614):
        assert c.filled.template == "w = sympy.symbols('w')"
        E.python_checks(c.filled, Q614, set())  # L93 reads `w` as the lane-fixed name
        assert LS.symbol_name_problems(c.filled.body, Q614, "")  # without the declaration `w` is ungrounded
        foreign = "import sympy\nu, w = sympy.symbols('u w')\nprint(u + w)"
        assert LS.symbol_name_problems(foreign, Q614, c.filled.template)  # any other name still fails L93


def test_an_op_that_takes_a_letter_refuses_a_lane_that_declares_none():
    lane = op_lane("6.14.2", "t", "declare: functions=f", "op: inverse_function(m1)")
    with pytest.raises(OC.CompileError) as exc:
        OC.fill_variants(lane, Q614)
    assert exc.value.code == "undeclared_letter"


def test_a_declared_letter_the_question_writes_is_refused():
    lane = op_lane("6.14.2", "t", "declare: functions=f letters=x", "op: inverse_function(m1)")
    with pytest.raises(OC.CompileError) as exc:
        OC.fill_variants(lane, Q614)
    assert exc.value.code == "declared_letter_written"


def test_a_declared_letter_does_not_reach_an_op_that_takes_none():
    lane = op_lane("5.2.1", "t", "declare: letters=w", "op: solve_for(m1, v1)")
    for c in OC.fill_variants(lane, "Solve $x + 3 = 9$ for $x$."):
        assert "w" not in c.filled.body and c.filled.template == ""


@pytest.mark.parametrize("question", ["Find the inverse function for $f(x) = x^2 + 2x$.",
                                      "Find the inverse function for $f(x) = (2x + 4)/(x + 2)$."])
def test_inverse_function_steps_aside_when_f_is_not_one_to_one_by_its_shape(question):
    """x^2 + 2x has two branches (`[0]` would pick one by sympy's order); (2x + 4)/(x + 2) is constant."""
    lane = op_lane("6.14.2", "t", "declare: functions=f letters=w", "op: inverse_function(m1)")
    with pytest.raises(OC.CompileError) as exc:
        OC.fill_variants(lane, question)
    assert exc.value.code == "no_emitter"


# ---------------------------------------------------------------- bezout_family programs


def test_bezout_family_consumes_the_written_zero():
    lane = op_lane("8.6", "t", *FAMILY)
    (c,) = OC.fill_variants(lane, "Find all integer pairs with $10x+16y=0$.")
    assert c.filled.body.endswith("print(sympy.FiniteSet(*sympy.diophantine(10 * x + 16 * y)))") and c.consumed == {"0"}
