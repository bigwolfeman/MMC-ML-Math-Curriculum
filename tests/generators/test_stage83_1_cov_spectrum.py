"""Stages 83.1 / 83.8 (covariance -> spectrum): every ``=`` is one operation.

2026-09-05. After the 82.x stages graduated in ~2k steps each, the live d512
run sat on 83.1 at a 0.48-0.80 holdout. Every logged miss was a fused link:
``λ=(8±8/3)/2=16/3,8/3`` (the model emitted ``8/3,32/3`` -- the conversion
and the sum, minus the halving), ``σ₁₂=4·2/3+(−4)·1/3−0=4/3``,
``\\detΣ=4·4−4/3²=128/9``. Same defect as 77.6 and 80.7, same repair: the
chains below are read back link by link as exact Fractions, and adjacent
links must differ, so a fused step and a restated step both fail.

The shape is pinned too: the symmetry facts that replace the term-by-term
y-side arithmetic are asserted to be TRUE of the law they are stated for, and
the instance filters (integer covariance, even a−b) are asserted, because the
honest trace only fits under 512 tokens on those instances.
"""
from __future__ import annotations

import collections
from fractions import Fraction

from .trace_links import (
    MINUS,
    draw as _draw,
    line as _line,
    links as _links,
    one_op_per_link as _one_op_per_link,
    rat as _rat,
    value as _value,
)


def _law(data):
    cov = data["checks"][0]
    atoms = [((_rat(pt[0]), _rat(pt[1])), _rat(p)) for pt, p in zip(cov["support"], cov["probs"])]
    return sorted(atoms)


def _sigma(law):
    ex = sum(p * x for (x, _), p in law)
    ey = sum(p * y for (_, y), p in law)
    s11 = sum(p * x * x for (x, _), p in law) - ex * ex
    s22 = sum(p * y * y for (_, y), p in law) - ey * ey
    s12 = sum(p * x * y for (x, y), p in law) - ex * ey
    return ex, ey, s11, s12, s22


def _check_covariance_lines(lines, law):
    ex, ey, s11, s12, s22 = _sigma(law)
    neg = law == sorted(((-x, -y), p) for (x, y), p in law)
    swap = law == sorted(((y, x), p) for (x, y), p in law)
    comonotone = all(x == y for (x, y), _ in law)
    sym = [line for line in lines if line.startswith("fact: P(x,y)=")]
    assert (len(sym) == 1) == (neg or swap), (sym, neg, swap)
    if sym:
        assert (f"P({MINUS}x,{MINUS}y)" in sym[0]) == neg and ("P(y,x)" in sym[0]) == swap, sym
    if neg:
        assert ex == ey == 0
        assert "eval: E[x]=E[y]=0" in lines
    else:
        _one_op_per_link(_line(lines, "eval: E[x]="), ex)
        if swap:
            assert f"eval: E[y]=E[x]={ex}".replace("-", MINUS) in lines, lines
        else:
            _one_op_per_link(_line(lines, "eval: E[y]="), ey)
    # σ₁₁: either the constant-square citation or a full chain.
    s11_text = _line(lines, "eval: σ₁₁=")
    if s11_text.startswith("E[x²]"):
        squares = {x * x for (x, _), _ in law}
        assert len(squares) == 1, (law, s11_text)
        _one_op_per_link(s11_text.split("=", 2)[2], s11)
    else:
        _one_op_per_link(s11_text, s11)
    s12_text = _line(lines, "eval: σ₁₂=")
    if comonotone:
        assert "fact: P(x≠y)=0" in lines
        assert s12_text.endswith(f"=σ₁₁={s11}".replace("-", MINUS)), s12_text
        assert s12 == s11
    else:
        assert "fact: P(x≠y)=0" not in lines
        _one_op_per_link(s12_text, s12)
    if swap:
        assert f"eval: σ₂₂=σ₁₁={s11}".replace("-", MINUS) in lines, lines
        assert s22 == s11
    else:
        _one_op_per_link(_line(lines, "eval: σ₂₂="), s22)
    det = s11 * s22 - s12 * s12
    _one_op_per_link(_line(lines, "eval: \\detΣ="), det)
    assert _line(lines, "gate: ") == f"{s11}≥0, {s22}≥0, {det}≥0".replace("-", MINUS)
    return s11, s12, s22, det


def _check_spectrum_lines(lines, s11, s12, s22, det, expected_pair: str):
    trace = s11 + s22
    tr_text, det_text = _line(lines, "eval: \\operatorname{tr}M=").split(", \\det M=")
    assert tr_text.startswith("σ₁₁+σ₂₂="), tr_text
    _one_op_per_link(tr_text.split("=", 1)[1], trace)
    assert Fraction(det_text.replace(MINUS, "-")) == det
    d_text, root_text = _line(lines, "eval: D=").split(", √D=")
    disc = trace * trace - 4 * det
    _one_op_per_link(d_text, disc)
    root = Fraction(root_text.replace(MINUS, "-"))
    assert root * root == disc, (root, disc)
    lam = _line(lines, "eval: λ=")
    links = _links(lam)
    assert links[-1] == expected_pair, (lam, expected_pair)
    first, second = ((trace + root) / 2, (trace - root) / 2)
    pair = [Fraction(v.replace(MINUS, "-")) for v in links[-1].split(",")]
    if pair[0] != first:
        first, second = second, first
    assert pair == [first, second], (lam, pair)
    for link in links:
        left, right = link.split(",")
        assert _value(left) == first and _value(right) == second, (lam, link)
    assert all(a != b for a, b in zip(links, links[1:])), ("a link restates its neighbour", lam)


def test_83_1_every_link_is_one_operation():
    for seed in range(400):
        problem, data, lines = _draw("83.1", seed)
        law = _law(data)
        s11, s12, s22, det = _check_covariance_lines(lines, law)
        _check_spectrum_lines(lines, s11, s12, s22, det, problem.answer.removeprefix("eigs="))
        assert lines[0] == "given: P0" and lines[-2] == "check: recompute"
        assert "family=" not in "\n".join(lines) and "verified_by" not in "\n".join(lines)


def test_83_8_every_link_is_one_operation():
    for seed in range(300):
        problem, data, lines = _draw("83.8", seed)
        law = _law(data)
        s11, s12, s22, det = _check_covariance_lines(lines, law)
        top = problem.answer.removeprefix("max_var=")
        lam = _line(lines, "eval: λ=").split("=")[-1].split(",")
        assert top in lam, (lam, top)
        _check_spectrum_lines(lines, s11, s12, s22, det, _line(lines, "eval: λ=").split("=")[-1])
        # 83.8's question states P(x=y); the trace cites it rather than atoms.
        agree = _line(lines, "fact: P(xy=")
        assert "=P(x=y)=" in agree and "P(x≠y)=" in agree, agree
        assert "fact: P(x,y)=P(−x,−y)=P(y,x)" in lines


def test_instances_are_integer_covariance_and_even_gap():
    """The honest trace fits under 512 tokens only on these instances."""
    from olympiad_data.generators import verified_goal_breadth_c4 as c4

    for scale, p in c4._PM_ONE_INSTANCES + c4._ZERO_MEAN_INSTANCES:
        assert (Fraction(scale * scale) * (4 * p - 1)).denominator == 1, (scale, p)
    for a, b in c4._COMONOTONE_INSTANCES:
        assert (a - b) % 2 == 0 and a != b, (a, b)
    assert len(c4._PM_ONE_INSTANCES) >= 20 and len(c4._ZERO_MEAN_INSTANCES) >= 24
    assert len(c4._COMONOTONE_INSTANCES) >= 120


def test_answers_are_not_guessable():
    # Measured at 2,000 draws: 83.1 27 answers, modal 0.123 (a comonotone
    # value); 83.8 17 answers, modal 0.095.
    for stage, floor_distinct, modal_cap in (("83.1", 20, 0.16), ("83.8", 15, 0.14)):
        answers = collections.Counter(_draw(stage, seed)[0].answer for seed in range(1000))
        assert len(answers) >= floor_distinct, (stage, len(answers))
        assert answers.most_common(1)[0][1] / 1000 < modal_cap, (stage, answers.most_common(3))


def test_law_surface_prints_negation_pairs_once():
    saw_pair = saw_plain = False
    for seed in range(200):
        problem, data, _ = _draw("83.1", seed)
        law = _law(data)
        neg = law == sorted(((-x, -y), p) for (x, y), p in law)
        if neg:
            # Two pairs on the zero-mean lane; one pair when the comonotone
            # lane draws (a, −a).
            assert "±(" in problem.question_template and problem.question_template.count("@") == len(law) // 2
            saw_pair = True
        else:
            assert "±(" not in problem.question_template
            saw_plain = True
    assert saw_pair and saw_plain
