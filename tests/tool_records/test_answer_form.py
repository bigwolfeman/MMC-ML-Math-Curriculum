"""L95 (STYLE v2.5): the boxed answer transcribes the print, so a program that
prints the answer's value in another form fails. The cases are real: the
form scan of the bands 2-6 admission snapshot (2026-09-29) and the B2 design
drafts. Where a sign sits is notation and passes."""
import pytest

from olympiad_data.tool_records import admission as A
from olympiad_data.tool_records import comparator as C

# (guess in DSL notation, program stdout, type, the lane's `read:` line)
SAME_FORM = [
    ("E/(λ − V)", "-E/(V - λ)", "lexpr", None),            # 5.8.4: sign placement only
    ("(s − e)/(ν − a)", "(e - s)/(a - ν)", "lexpr", None),  # 6.13.1
    ("−λ/(q − i)", "λ/(i - q)", "lexpr", None),             # 6.13.1
    ("(x + 2)(x + 3)", "(x + 2)*(x + 3)", "expr", None),
    ("√3 − √2", "-sqrt(2) + sqrt(3)", "expr", None),
    ("4x^2(5x + 7)", "4*x**2*(5*x + 7)", "expr", None),
    ("\\frac{13(11−\\sqrt{61})}{60}", "(143 - 13*sqrt(61))/60", "expr", '\\frac{$0($1-\\sqrt{$2})}{$3} => $0 * ($1 - sqrt($2)) / $3'),
]

OTHER_FORM = [
    ("5", "log(3125)/log(5)", "expr", None),                       # 6.10.1 change_of_base, 40/40 admitted
    ("\\frac{13(11−\\sqrt{61})}{60}", "13/(sqrt(61) + 11)", "expr", '\\frac{$0($1-\\sqrt{$2})}{$3} => $0 * ($1 - sqrt($2)) / $3'),  # 6.11.4, 40/40 admitted
    ("4x^2(5x + 7)", "20*x**3 + 28*x**2", "expr", None),           # B2 draft: factor question printing the input
    ("891t^3 − 9,801t^2 + 98,901t", "891*t*(t**2 - 11*t + 111)", "expr", None),  # B2: expand question printing a factored form
    ("\\frac{5x − 3}{x − 2}", "2*x/(x - 2) + (3*x - 3)/(x - 2)", "expr", '\\frac{$0}{$1} => $0 / $1'),  # B2: simplify question printing the sum
    ("\\frac{64}{x^2 − 6x − 7}", "64/((x - 7)*(x + 1))", "expr", '\\frac{$0}{$1} => $0 / $1'),
]


@pytest.mark.parametrize("guess,out,typ,read", SAME_FORM)
def test_same_form_accepts_notation_differences(guess, out, typ, read):
    g, o = C.read_guess(C.to_render_minus(guess), typ, read), C.read_stdout(out, typ)
    assert C.same(g, o, typ)
    assert C.same_form(g, o, typ)


@pytest.mark.parametrize("guess,out,typ,read", OTHER_FORM)
def test_same_form_rejects_a_value_equal_print_in_another_form(guess, out, typ, read):
    g, o = C.read_guess(C.to_render_minus(guess), typ, read), C.read_stdout(out, typ)
    assert C.same(g, o, typ), "the case must be value-equal, or it tests `same`, not the form"
    assert not C.same_form(g, o, typ)


def test_one_element_list_reads_as_its_element():
    g, o = C.read_guess("−2", "set", None), C.read_stdout("[-2]", "set")
    assert C.same_form(g, o, "set")


def test_scalar_types_have_one_form():
    assert C.same_form(C.read_guess("1,364", "int", None), C.read_stdout("1364", "int"), "int")


class _Draw:
    stage, seed, lane, question, answer = "6.10.1", 1, "change_of_base", "Q", "5"


def test_admission_rejects_a_print_in_another_form():
    res = {"rc": 0, "out": "log(3125)/log(5)\n", "err": "", "exc": ""}
    assert A.judge_python(res, _Draw(), ("expr", None))[0] == "answer_form_mismatch"
    ok = dict(res, out="5\n")
    assert A.judge_python(ok, _Draw(), ("expr", None)) == (None, "")


def _block(form_reject: str):
    from olympiad_data.tool_records import lane_spec as LS
    return LS.Lane(path="t.md", line=1, header={"stage": "6.3.1", "lane": "factor_gcf other", "tool": "python",
                                                "form-reject": form_reject})


def test_form_reject_parses_seeds_per_lane():
    qid, seeds = _block("D-38 factor_gcf=8,39 other=5").form_rejects()
    assert qid == "D-38" and seeds == {"factor_gcf": {8, 39}, "other": {5}}


@pytest.mark.parametrize("bad", ["factor_gcf=8", "D-38", "D-38 nolane=3", "D-38 factor_gcf=8,x"])
def test_form_reject_refuses_a_malformed_line(bad):
    b = _block(bad)
    b.form_rejects()
    assert b.errors, bad
