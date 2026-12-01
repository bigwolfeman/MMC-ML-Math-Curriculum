"""34.1's answer WAS a single `true`/`false` bit -- worth 50% on `gen_em` to a
model that never evaluated anything. The metric cannot distinguish reasoning
from a coin flip on one bit, and the 10-15x answer-token weighting landed on a
single near-empty token.

Unlike the verdict stages this session already converted to verdict+witness
(see `test_verdict_stages_carry_a_witness.py`), no witness applies here: a
truth-table row evaluates a formula, it doesn't refute or refine a claim. The
fix changes the TASK instead -- report the truth VECTOR over every assignment,
which is what "truth-table evaluation" (the stage's own name) actually means
and the single-row version never delivered.

Non-uniqueness is the trap this class of fix always risks: if the row order
were left implicit, `0101` and `0011` are both "correct" readings of the same
formula under different orderings of (P,Q). The question states the variable
order AND the row labels explicitly; the oracle recomputes the vector from
`cert_payload`'s `expr`+`vars` using that same declared order -- never from the
generator's answer string -- so a generator that used the wrong order, or
mis-evaluated a row, fails certification instead of certifying its own mistake.
"""
from __future__ import annotations

import random
import re

import olympiad_data.generators  # noqa: F401  registers every generator
from olympiad_data.certification import build_certification_report
from olympiad_data.generators.registry import GeneratorRegistry

STAGE = "34.1"
REGISTRY_NAME = "boolean_logic_34_1"
DRAWS = 400


def _generator():
    names = GeneratorRegistry.for_stage(STAGE, instantiate=False)
    assert names == [REGISTRY_NAME], names
    return GeneratorRegistry.get(names[0])


def _problems(draws: int = DRAWS, base_seed: int = 0, problem_type=None):
    gen = _generator()
    for seed in range(draws):
        yield seed, gen.generate(problem_type=problem_type, _rng=random.Random(base_seed + seed))


def _given(problem) -> str:
    return next(s.content for s in problem.steps if s.content.startswith("given:"))


def test_answer_is_a_bit_string_of_the_declared_length():
    """Old answer: `true`/`false`. New answer: one char per declared row."""
    for seed, problem in _problems():
        answer = str(problem.answer)
        order = re.search(r"order=\(([^)]*)\)", _given(problem)).group(1)
        n_vars = len(order.split(","))
        assert answer, f"seed {seed}: empty answer"
        assert len(answer) == 2 ** n_vars, (seed, answer, order)
        assert set(answer) <= {"0", "1"}, f"seed {seed}: non-bit char in {answer!r}"


def test_row_order_is_declared_in_the_question_and_is_standard_binary_counting():
    """`0101` under (P,Q) is `0011` under (Q,P) for the identical formula -- an
    undeclared order makes the vector a non-unique target. The question must
    name the variable order AND spell out the row labels, and those labels
    must be standard binary counting (0, 1, 2, ... in the stated variables),
    matching the enumeration the oracle independently reproduces."""
    for seed, problem in _problems(draws=150):
        assert "order=(" in problem.question_template, (seed, problem.question_template)
        given = _given(problem)
        order_match = re.search(r"order=\(([^)]*)\)", given)
        rows_match = re.search(r"rows=\[([^\]]*)\]", given)
        assert order_match and rows_match, (seed, given)
        row_labels = rows_match.group(1).split(",")
        n_vars = len(order_match.group(1).split(","))
        assert len(row_labels) == len(problem.answer) == 2 ** n_vars, (seed, row_labels)
        expected_labels = [format(i, f"0{n_vars}b") for i in range(2 ** n_vars)]
        assert row_labels == expected_labels, (seed, row_labels, expected_labels)


def test_every_row_is_derived_not_asserted():
    """A bare `vector=XXXX` line with nothing deriving it would be exactly the
    magic-jump/ceremony defect this whole audit exists to remove. There must be
    one `eval:` line per row, each showing both operator applications (literal
    reads -> inner op -> outer op), and each row's final character must equal
    the corresponding bit of the answer -- the vector is a readout of the
    trace, not an independent claim next to it."""
    for seed, problem in _problems(draws=250):
        lines = [s.content for s in problem.steps]
        eval_lines = [line for line in lines if line.startswith("eval:")]
        answer = str(problem.answer)
        assert len(eval_lines) == len(answer), (seed, eval_lines, answer)
        for i, line in enumerate(eval_lines):
            assert line.count("→") == 2, (seed, line)
            final_bit = line.rsplit("=", 1)[1]
            assert final_bit == answer[i], (seed, line, answer, i)


def test_answer_space_is_no_longer_guessable():
    """Before this change the answer space was {true, false} -- a coin flip."""
    answers = [str(p.answer) for _s, p in _problems(draws=1200)]
    distinct = set(answers)
    assert len(distinct) >= 10, (len(distinct), sorted(distinct))
    modal = max(answers.count(a) for a in distinct) / len(answers)
    assert modal <= 0.35, f"modal answer covers {modal:.0%} of draws"


def test_formula_depends_on_every_declared_variable():
    """A vector over rows the formula cannot tell apart is padding.

    The three literals are drawn independently, so unfiltered draws produce
    formulas that never mention one of the declared variables -- measured at
    10.2% of 600 seeds before the filter. Every row pair differing only in the
    ignored variable is then a duplicate: the answer declares 4 rows and
    carries 2 bits, and the constant vectors `1111`/`0000` alone took 31% of
    the answer mass. Requiring genuine dependence on each variable also rules
    out tautologies and contradictions, which are guessable without reading
    the formula at all.
    """
    for seed, problem in _problems(draws=600):
        given = _given(problem)
        order = re.search(r"order=\(([^)]*)\)", given).group(1).split(",")
        answer = str(problem.answer)
        bits = {format(i, f"0{len(order)}b"): c for i, c in enumerate(answer)}
        for i in range(len(order)):
            flipped = {
                row: bits[row[:i] + str(1 - int(row[i])) + row[i + 1:]] for row in bits
            }
            assert any(bits[r] != flipped[r] for r in bits), (
                f"seed {seed}: φ ignores {order[i]}, so half its rows are "
                f"duplicates: {given} -> {answer}"
            )


def test_no_subexpression_has_twin_operands():
    """`(!P&!P)` renders as `!P=1,!P=1 → 1&1=1`: a step that teaches nothing.

    26.2% of unfiltered draws contained one. This is an SNR property, not an
    answer property, so no guessability check would catch its return.
    """
    twin = re.compile(r"\((!?)([A-Z])(?:&|\||\^|->)\1\2\)")
    for seed, problem in _problems(draws=600):
        phi = re.search(r"φ=(.+?), order=", _given(problem)).group(1)
        assert not twin.search(phi), f"seed {seed}: twin-operand subexpression in {phi}"


def test_every_two_variable_vector_that_can_exist_does():
    """`&`/`|` over literals is monotone in those literals, so XOR-shaped
    vectors (`0110`, `1001`) were unreachable at every seed until `^`/`->`
    joined the operator pool. Exactly 10 of the 16 two-variable vectors survive
    the dependence filter (16 - 2 constants - 4 single-variable); all 10 must
    actually occur, or the operator pool has silently narrowed again.
    """
    answers = {str(p.answer) for _s, p in _problems(draws=1200)}
    single_var = {"0011", "1100", "0101", "1010"}
    expected = {format(i, "04b") for i in range(16)} - {"0000", "1111"} - single_var
    assert answers == expected, sorted(expected - answers)


def test_oracle_recomputes_the_vector_independently():
    """The oracle derives the vector from cert_payload's `expr`+`vars`, never
    from the generator's answer string -- a wrong row fails certification
    instead of certifying its own mistake."""
    for seed, problem in _problems(draws=200):
        report = build_certification_report(problem, policy="olympiad_certified", use_z3=False)
        assert report.accepted, (seed, problem.answer, report.achieved_level)


def test_edge_lane_is_reachable_and_well_formed():
    for seed, problem in _problems(draws=60, problem_type="edge"):
        answer = str(problem.answer)
        assert answer, seed
        assert set(answer) <= {"0", "1"}, (seed, answer)


def test_generation_is_deterministic_per_seed():
    gen = _generator()
    for seed in (11, 202, 3003):
        a = gen.generate(_rng=random.Random(seed))
        b = gen.generate(_rng=random.Random(seed))
        assert a.question_template == b.question_template
        assert tuple(s.content for s in a.steps) == tuple(s.content for s in b.steps)
        assert a.answer == b.answer
