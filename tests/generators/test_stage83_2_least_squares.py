"""Stages 83.2 / 83.7 (exact least squares): every ``=`` is one operation.

2026-09-05. After 83.1 graduated on its one-op chains (~3k steps), the live
d512 run sat on 83.2 for 7k steps at a 0.2-0.6 holdout. Three of four logged
misses were the sufficient statistic ``Σa₂y`` printed as a bare total
(``Σa₂y=21`` for t=[4,−1,1], y=[5,5,4]; it is 19), and the fourth fused
``3·12−(−1)·3`` with its double negative into ``45``. The renderer now writes
each statistic, the determinant and both Cramer coordinates as chains that
this test reads back link by link as exact Fractions against values
recomputed from the design in the certificate payload.
"""
from __future__ import annotations

import collections
import re
from fractions import Fraction

from olympiad_data.generators.verified_goal_steps_c4 import _normal_equations_2x2

from .trace_links import MINUS, draw as _draw, line as _line, links as _links, one_op_per_link, rat, value

_RW = re.compile(r"^(.+)β₀\+(.+)β₁=(.+)$")


def _design(data):
    check = next(c for c in data["checks"] if c["op"] == "normal_equations_2x2")
    rows = [[rat(v) for v in row] for row in check["A"]]
    ys = [rat(v) for v in check["y"]]
    return check, rows, ys


def _stats(rows, ys):
    n = Fraction(len(rows))
    st = sum((r[1] for r in rows), Fraction(0))
    st2 = sum((r[1] * r[1] for r in rows), Fraction(0))
    sy = sum(ys, Fraction(0))
    sty = sum((r[1] * y for r, y in zip(rows, ys)), Fraction(0))
    return n, st, st2, sy, sty


def _check_ols_lines(lines, rows, ys, answer: str, *, y_sum_given: bool):
    n, st, st2, sy, sty = _stats(rows, ys)
    n_text, st_text = _line(lines, "eval: n=").split(", Σt=")
    assert Fraction(n_text) == n
    one_op_per_link(st_text, st)
    st2_text = _line(lines, "eval: Σt²=")
    assert st2_text.count("²") == len(rows), st2_text  # every row squared, then summed
    one_op_per_link(st2_text, st2)
    sy_text = _line(lines, "eval: Σy=")
    if y_sum_given:
        assert sy_text == f"T={sy}".replace("-", MINUS), sy_text
    else:
        assert "·" not in sy_text, ("Σy multiplies by the intercept", sy_text)
        one_op_per_link(sy_text, sy)
    sty_text = _line(lines, "eval: Σty=")
    assert sty_text.count("·") == len(rows), sty_text  # every product shown
    one_op_per_link(sty_text, sty)
    rw = [text for text in lines if text.startswith("rw: ")]
    assert len(rw) == 2, lines
    for text, (a, b, rhs) in zip(rw, ((n, st, sy), (st, st2, sty))):
        m = _RW.match(text[4:])
        assert m, text
        assert (value(m.group(1)), value(m.group(2)), value(m.group(3))) == (a, b, rhs), text
    det = n * st2 - st * st
    det_text = _line(lines, "eval: \\det=")
    assert det_text.count("·") == 2, det_text
    one_op_per_link(det_text, det)
    if det == 0:
        assert answer == "no_unique_solution"
        assert "gate: \\det=0⇒∄!β" in lines
        assert not any(text.startswith("eval: β") for text in lines), lines
        return
    b0, b1 = (st2 * sy - st * sty) / det, (n * sty - st * sy) / det
    assert answer == f"beta=({_fs(b0)},{_fs(b1)})", (answer, b0, b1)
    for name, expected, terms in (("β₀", b0, (st2, sy, st, sty)), ("β₁", b1, (n, sty, st, sy))):
        chain = _line(lines, f"eval: {name}=")
        parts = one_op_per_link(chain, expected)
        assert parts[0].count("·") == 2 and parts[0].endswith(f"/{_par(det)}"), chain
        # products evaluated, then the signed difference, then the quotient
        assert parts[1].startswith("(") and parts[1].endswith(f"/{_par(det)}"), chain
        assert "·" not in parts[1], chain
        assert parts[-1] == _fs(expected).replace("-", MINUS), chain


def _fs(v: Fraction) -> str:
    return str(v.numerator) if v.denominator == 1 else f"{v.numerator}/{v.denominator}"


def _par(v: Fraction) -> str:
    text = _fs(v).replace("-", MINUS)
    return f"({text})" if text.startswith(MINUS) else text


def test_83_2_every_link_is_one_operation():
    outcomes = collections.Counter()
    for seed in range(400):
        problem, data, lines = _draw("83.2", seed)
        check, rows, ys = _design(data)
        assert all(row[0] == 1 for row in rows)
        _check_ols_lines(lines, rows, ys, problem.answer, y_sum_given=False)
        outcomes[problem.answer == "no_unique_solution"] += 1
        assert lines[-2] == "check: recompute"
    assert outcomes[True] > 0 and outcomes[False] > 0, outcomes


def test_83_7_cites_the_given_total_and_verifies_it():
    for seed in range(300):
        problem, data, lines = _draw("83.7", seed)
        check, rows, ys = _design(data)
        assert check.get("y_sum_given") is True
        assert f"T={sum(ys)}" in problem.question_template
        _check_ols_lines(lines, rows, ys, problem.answer, y_sum_given=True)
        total = _line(lines, "eval: Σ=")
        assert _links(total)[-1] == str(sum(ys)).replace("-", MINUS), total


def test_generic_design_names_the_columns():
    """A design whose first column is not the intercept keeps the Σa names."""
    rows = [[Fraction(v) for v in row] for row in [[2, 1], [1, 3], [-1, 2]]]
    ys = [Fraction(v) for v in [1, 0, 4]]
    expected = {
        "eval: Σa₁²=": sum(r[0] * r[0] for r in rows),
        "eval: Σa₁a₂=": sum(r[0] * r[1] for r in rows),
        "eval: Σa₂²=": sum(r[1] * r[1] for r in rows),
        "eval: Σa₁y=": sum(r[0] * y for r, y in zip(rows, ys)),
        "eval: Σa₂y=": sum(r[1] * y for r, y in zip(rows, ys)),
    }
    a11, a12, a22 = expected["eval: Σa₁²="], expected["eval: Σa₁a₂="], expected["eval: Σa₂²="]
    b1, b2 = expected["eval: Σa₁y="], expected["eval: Σa₂y="]
    det = a11 * a22 - a12 * a12
    beta = [(a22 * b1 - a12 * b2) / det, (a11 * b2 - a12 * b1) / det]
    lines = _normal_equations_2x2({
        "A": [[2, 1], [1, 3], [-1, 2]], "y": [1, 0, 4],
        "solution": [[b.numerator, b.denominator] for b in beta],
    })
    for prefix, total in expected.items():
        one_op_per_link(_line(lines, prefix), total)
    one_op_per_link(_line(lines, "eval: \\det="), det)
    one_op_per_link(_line(lines, "eval: β₀="), beta[0])
    one_op_per_link(_line(lines, "eval: β₁="), beta[1])


def test_answers_are_not_guessable():
    for stage, floor_distinct, modal_cap in (("83.2", 150, 0.35), ("83.7", 150, 0.05)):
        answers = collections.Counter(_draw(stage, seed)[0].answer for seed in range(1000))
        assert len(answers) >= floor_distinct, (stage, len(answers))
        assert answers.most_common(1)[0][1] / 1000 < modal_cap, (stage, answers.most_common(3))
