"""The program design checker (`scripts/trace_design/check_programs.py`, Spec 03 T-102).

Contract under test, on the real B2 drafts that DESIGN-GUIDE §5 cites (drawn
on the training path, run in the sandbox):
- N-5 no-op call: draft #21 (`sympy.collect` on 6.1.1 `combine_linear` seed
  1) prints `6*x + 7` with or without the call, so it fails `noop`;
- N-6 parked answer: draft #117 (`sympy.checksol` on 6.5.2 `factor_lead_ac`
  seed 2) binds the roots `r1, r2 = (-3, 6)`, and 6 is in the answer but not
  in the question, so it fails `parked_answer`;
- N-7 dead literal binding: draft #129 (`sympy.gcd_list` on 6.3.1
  `factor_gcf` seed 1) binds `degree` and never reads it, so it fails
  `dead_binding`;
- a clean program (draft #27, `sympy.factor_terms` on the same draw as #129)
  has no finding at all; #129 without its dead name has no FAIL and one
  UNGROUNDED line (the dead name was hiding the question's 3).
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "scripts/trace_design"))

import check_programs as CP  # noqa: E402

# Copied byte for byte from /tmp/claude-1000/api/design/B2_drafts.jsonl (lines 22, 118, 130, 28).
N5_COLLECT = {"call": "sympy.collect", "stage": "6.1.1", "lane": "combine_linear", "seed": 1, "type": "expr", "read": None,
              "program": "import sympy\nx = sympy.symbols('x')\nprint(sympy.collect(-2 * x + 8 * x + 7, x))", "sibling": False}
N6_CHECKSOL = {"call": "sympy.checksol", "stage": "6.5.2", "lane": "factor_lead_ac", "seed": 2, "type": "record",
               "read": "x = $0, $1 => {($0, $1)}",
               "program": "import sympy\nx = sympy.symbols('x')\nr1, r2 = (-3, 6)\nok = sympy.checksol(sympy.Eq(3 * x ** 2 - 9 * x - 54, 0), {x: r1}) and sympy.checksol(sympy.Eq(3 * x ** 2 - 9 * x - 54, 0), {x: r2})\nprint({(r1 * int(ok), r2 * int(ok))})",
               "sibling": False}
N7_GCD_LIST = {"call": "sympy.gcd_list", "stage": "6.3.1", "lane": "factor_gcf", "seed": 1, "type": "expr", "read": None,
               "program": "import sympy\nx = sympy.symbols('x')\ndegree, factored_power = (3, 2)\nc = sympy.gcd_list([20, 28])\nprint(c * x ** factored_power * (20 // c * x + 28 // c))",
               "sibling": False}
CLEAN = {"call": "sympy.factor_terms", "stage": "6.3.1", "lane": "factor_gcf", "seed": 1, "type": "expr", "read": None,
         "program": "import sympy\nx = sympy.symbols('x')\nprint(sympy.factor_terms(20 * x ** 3 + 28 * x ** 2))", "sibling": False}
N7_FIXED = {**N7_GCD_LIST, "program": N7_GCD_LIST["program"].replace("degree, factored_power = (3, 2)\n", "factored_power = 2\n")}


@pytest.fixture(scope="module")
def results():
    """{draft name: [Finding]} from one drafts-mode run over the five drafts."""
    named = {"n5": N5_COLLECT, "n6": N6_CHECKSOL, "n7": N7_GCD_LIST, "clean": CLEAN, "n7_fixed": N7_FIXED}
    items, early = CP.draft_items(list(named.values()))
    assert not early, early  # every host lane is a real Python host with a varying answer
    findings = early + CP.check_items(items, workers=2)
    by_index = {f"#{i}": name for i, name in enumerate(named)}
    out = {name: [] for name in named}
    for f in findings:
        out[by_index[f.tag.split()[0]]].append(f)
    return out


def fails(fs, check=None):
    return [f for f in fs if f.level == "fail" and (check is None or f.check == check)]


def test_n5_noop_call_fails(results):
    fs = fails(results["n5"])
    assert [f.check for f in fs] == ["noop"], fs
    assert "sympy.collect does nothing here" in fs[0].msg and "'6*x + 7'" in fs[0].msg


def test_n6_parked_answer_fails(results):
    fs = fails(results["n6"], "parked_answer")
    assert len(fs) == 1 and "['6']" in fs[0].msg, results["n6"]


def test_n7_dead_literal_binding_fails(results):
    fs = fails(results["n7"])
    assert [f.check for f in fs] == ["dead_binding"], fs
    assert "['degree']" in fs[0].msg


def test_clean_program_passes(results):
    assert results["clean"] == [], results["clean"]


def test_n7_without_its_dead_name_shows_the_grounding_gap_the_name_hid(results):
    """The dead `degree = 3` was the only place the question's 3 (`20x^3`)
    appeared: drop it and the program runs clean but is ungrounded (L30)."""
    fs = results["n7_fixed"]
    assert fails(fs) == [], fs
    assert [(f.check, f.level) for f in fs] == [("ungrounded", "ungrounded")] and "['3']" in fs[0].msg, fs


def test_noop_candidates_unwrap_every_module_call_but_the_exempt_ones():
    prog = "import sympy\nx = sympy.symbols('x')\nprint(sympy.solve(sympy.Eq(sympy.expand((x - 1) * (x + 2)), 0), x))"
    assert [c for c, _ in CP.noop_candidates(prog, None)] == ["sympy.expand", "sympy.solve"]
    assert dict(CP.noop_candidates(prog, None))["sympy.expand"] == (
        "import sympy\nx = sympy.symbols('x')\nprint(sympy.solve(sympy.Eq((x - 1) * (x + 2), 0), x))")
    assert "sympy.Eq" in CP.NOOP_EXEMPT
    # a call whose first argument is a plain number is never unwrapped (`sympy.Integer(5)` is not a transform)
    assert CP.noop_candidates("import sympy\nprint(sympy.Integer(5) + 1)", None) == []


def test_question_numbers_read_latex_arguments_whole_and_lists_split():
    """8.5 seed 4 states `\\pmod{1,000}`: one number, 1000 (a LaTeX argument is not a list);
    a structure `[100,200,300]` states three numbers."""
    assert CP.text_numbers(r"Find $n \pmod{1,000}$ if $1,000\mid 17n$.") == {"1000", "17"}
    assert CP.text_numbers(r"$\frac{1,200}{3}$") == {"1200", "3"}
    assert CP.text_numbers("Data: Ω=[100,200,300], x^{2}") == {"100", "200", "300", "2"}


# ---------------------------------------------------------------- Spec 03 T-309: the two checks the op agents found by hand

# Real draws (ignored/spec03/s3-3n/draws.jsonl) and the programs the op-table prototype wrote for them.
Q_INVERSE = "Solve or reject the modular equation $99x=1$ mod 25."  # 16.10 inverse_exists seed 1, answer 24
Q_GAP_GCD = r"Find the fixed gcd of $n+63$ and $n+75$ when $n \equiv 0 \pmod{12}$."  # 8.3 controlled_gap_gcd seed 11, answer 3
Q_PLACE = "What is $185.730$ $10^{1}$?"  # 4.1 decimal_place_value seed 5, answer 8
Q_UNION = "How many integers from 1 to 336 are divisible by 2, 3, or 7?"  # 15.9 three_divisibility_sets seed 1, answer 240
UNION_FLOORED = ("import itertools\nimport math\nd = (2, 3, 7)\nprint(sum((-1) ** (r + 1) * 336 // math.lcm(*s) "
                 "for r in range(1, len(d) + 1) for s in itertools.combinations(d, r)))")  # op-table prototype (N-43)
UNION_FIXED = UNION_FLOORED.replace("* 336 // math.lcm(*s)", "* (336 // math.lcm(*s))")  # ops/arith.py count_divisible_by_any


def static(question: str, answer: str, program: str) -> list:
    return [(f.check, f.level) for f in CP.static_findings(CP.Item("t", question, answer, program, "int"))
            if f.level != "ungrounded"]


def test_n45_noop_literal_fails_when_the_question_does_not_write_the_step():
    """N-45: the question's `= 1` and `≡ 0` substituted into a general form. Each 0/1 is a question number, so
    before this check the steps were REVIEW lines only."""
    assert static(Q_INVERSE, "24", "import sympy\nprint(sympy.mod_inverse(99, 25) * 1 % 25)") == [("noop_literal", "fail")]
    assert static(Q_GAP_GCD, "3", "import math\nprint(math.gcd(0 + 63, 0 + 75))") == [("noop_literal", "fail")] * 2
    # wrapped literals are the same step
    assert static(Q_GAP_GCD, "3", "import sympy\nprint(sympy.gcd(sympy.Integer(0) + 63, 75))") == [("noop_literal", "fail")]


def test_n45_the_fixed_programs_pass():
    assert static(Q_INVERSE, "24", "import sympy\nprint(sympy.mod_inverse(99, 25))") == []
    assert static(Q_GAP_GCD, "3", "import math\nn = 0\nprint(math.gcd(n + 63, n + 75))") == []


def test_n45_a_step_the_question_writes_stays_a_review_line():
    """`10 ** 1` where the question writes `10^{1}` is the question's operation (4.1 digit_at)."""
    prog = "import math\nfrom fractions import Fraction\nprint(math.floor(Fraction('185.730') / 10 ** 1) % 10)"
    assert static(Q_PLACE, "8", prog) == [("dead_arith", "review")]
    assert CP.question_writes_step("Expand $1x(x + 5)$.", "Mult", "1")
    assert not CP.question_writes_step(r"Solve $x \equiv 1 \pmod{4}$.", "Mult", "1")
    assert not CP.question_writes_step("Add $10 + 3$.", "Add", "0")  # 10 is not 0


def test_n43_floor_of_a_signed_product_fails_and_the_fixed_shape_passes():
    assert static(Q_UNION, "240", UNION_FLOORED) == [("neg_floor", "fail")]
    assert static(Q_UNION, "240", UNION_FIXED) == []
    # a bare negative dividend is not flagged (its floor can be the question's); a negative literal factor is
    assert CP.neg_floor(__import__("ast").parse("print(-7 // 2)")) == []
    assert CP.neg_floor(__import__("ast").parse("print(-3 * 7 // 2)")) == ["-3 * 7 // 2"]


def test_items_mode_runs_programs_against_an_exact_stdout(tmp_path, capsys):
    """The `items` source (T-309, an op's parity output): an exact `stdout` replaces the comparator, a wrong
    print fails `value`, the no-op test still runs, and `--json` writes every finding."""
    rows = [
        {"tag": "ok", "question": Q_UNION, "answer": "240", "program": UNION_FIXED, "type": "int", "stdout": "240\n"},
        {"tag": "wrong", "question": Q_UNION, "answer": "240", "program": UNION_FIXED.replace("336", "330"),
         "type": "int", "stdout": "240\n"},  # counts to 330: prints 236
        {"tag": "noop", "question": "Expand $6x + 7$.", "answer": "6*x + 7", "type": "expr",
         "program": "import sympy\nx = sympy.symbols('x')\nprint(sympy.expand(6 * x + 7))", "stdout": "6*x + 7\n"},
    ]
    src = tmp_path / "items.jsonl"
    src.write_text("".join(json.dumps(r) + "\n" for r in rows))
    out_json = tmp_path / "findings.jsonl"
    rc = CP.main(["items", str(src), "--json", str(out_json)])
    text = capsys.readouterr().out
    assert rc == 1, text
    fails_by_tag = {}
    for line in out_json.read_text().splitlines():
        f = json.loads(line)
        if f["level"] == "fail":
            fails_by_tag.setdefault(f["tag"], []).append(f["check"])
    assert fails_by_tag == {"wrong": ["value"], "noop": ["noop"]}, fails_by_tag
    assert text.splitlines()[0] == "PROGRAMS 3 ok 1 fail 2"


Q_PERCENT = "A value 791 increases by 23%. Find final value $F$."  # 6.21.1 model_percent (parity shape)
Q_EUCLID = "Generate a primitive Pythagorean triple from $m=24, n=1$."  # 16.x euclid_triple (parity shape)


def test_a_percent_states_100_so_the_denominator_is_not_a_parked_answer():
    """`23%` is 23/100: the 100 of `Fraction(23, 100)` and of the answer 97293/100 comes from the question's
    notation. Without a `%` the same literal is parked (the answer's denominator, stated nowhere)."""
    prog = "from fractions import Fraction\nprint(791 * (1 + Fraction(23, 100)))"
    assert static(Q_PERCENT, "97293/100", prog) == []
    assert static(Q_PERCENT.replace("23%", "23 hundredths"), "97293/100", prog) == [("parked_answer", "fail")]


def test_n45_a_power_of_a_substituted_1_fails():
    """`1 ** 2` is 1 whatever the exponent: Euclid's formula with the question's n = 1 substituted."""
    prog = "print(sorted([24 ** 2 - 1 ** 2, 2 * 24 * 1, 24 ** 2 + 1 ** 2]))"
    got = static(Q_EUCLID, "[48, 575, 577]", prog)
    assert got == [("noop_literal", "fail")] * 3, got  # `1 ** 2` twice and `2 * 24 * 1`
    bound = "m, n = (24, 1)\nprint(sorted([m ** 2 - n ** 2, 2 * m * n, m ** 2 + n ** 2]))"
    assert static(Q_EUCLID, "[48, 575, 577]", bound) == []
    assert CP.question_writes_step("Compute $1^{5} + 2$.", "Pow", "1", "left")


def test_n45_a_product_with_a_substituted_0_fails_unless_the_question_writes_it():
    """Vieta's form with the root 0 substituted: `6 * 0` is the product r1 r2, and it no longer depends on r1."""
    q = "Construct the monic quadratic in $n$ with roots $6$ and $0$."  # 6.19.2 poly_from_roots (parity shape)
    prog = "import sympy\nn = sympy.symbols('n')\nprint(n ** 2 - 6 * n + 6 * 0)"
    assert static(q, "n**2 - 6*n", prog) == [("noop_literal", "fail")]
    assert static("Evaluate $3 \\cdot 0 + 5$.", "5", "print(3 * 0 + 5)") == [("dead_arith", "review")]


def test_n45_a_written_coefficient_1_may_stand_before_any_letter():
    """5.10.2 writes `$a − 1β = −10$`: `1 * β` is the question's own coefficient (a Greek letter, not only a-z)."""
    q = "Change $a − 1β = −10$ to slope-intercept form?"  # 5.10.2 slope_intercept_form (real draw)
    prog = ("import sympy\nβ, a = sympy.symbols('β a')\n"
            "print(sympy.Eq(β, sympy.solve(sympy.Eq(a - 1 * β, -10), β)[0]))")
    assert static(q, "β = a + 10", prog) == [("dead_arith", "review")]
