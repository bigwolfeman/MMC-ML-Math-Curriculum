"""Repair queue D-72 (W-F1, maintainer go-ahead 2026-10-05): band-27 questions that hid a choice.

* 27.2 `on_line` / `between` and 27.3 `perpendicular` / `parallel` draw one surface per pair, so a question that
  names no relation leaves the verdict vocabulary unsaid (THE PRETRAINING CONTRACT: a hidden choice). Every
  question of those types now names both relations it decides between, and never prints the label itself.
* 27.14 drew a horizontal line on every draw, so the verdict could be read off the y-coordinates. Lines now take
  16 directions.

Each answer is checked against a decision that sympy's geometry makes from the question's numbers alone, a route
the generators do not take, so the answer is a function of the question.
"""
from __future__ import annotations

import random
import re
from collections import Counter

import pytest
import sympy as sp

import olympiad_data.generators  # noqa: F401
from olympiad_data.generators import GeneratorRegistry as R

DRAWS = 400


def _draws(name: str, types: tuple[str, ...]):
    gen, rng = R.get(name), random.Random(20261005)
    out = [gen.generate(_rng=rng) for _ in range(DRAWS)]
    return [p for p in out if p.problem_type in types]


def _ints(text: str) -> list[int]:
    return [int(x) for x in re.findall(r"-?\d+", text)]


def test_27_2_collinear_questions_name_both_relations_and_the_numbers_decide():
    draws = _draws("geo_incidence_27_2", ("on_line", "between"))
    assert {p.answer for p in draws} == {"on_line(P,A,B)", "between(P,A,B)"}
    for p in draws:
        q = p.question_template
        assert "strictly between A and B" in q and "on line AB" in q, q
        assert p.answer not in q
        a, b, pt = (sp.Point2D(*xy) for xy in zip(*[iter(_ints(q)[:6])] * 2))
        assert sp.Point.is_collinear(a, b, pt)
        inside = sp.Segment(a, b).contains(pt) and pt not in (a, b)
        assert p.answer == ("between(P,A,B)" if inside else "on_line(P,A,B)"), q


def test_27_3_direction_questions_name_both_relations_and_the_numbers_decide():
    draws = _draws("geo_parallel_perp_27_3", ("perpendicular", "parallel"))
    assert {p.answer for p in draws} == {"u⟂v", "u∥v"}
    for p in draws:
        q = p.question_template
        assert "perpendicular" in q and "parallel" in q, q
        assert "⟂" not in q and "∥" not in q
        u0, u1, v0, v1 = _ints(q)[:4]
        assert p.answer == ("u⟂v" if u0 * v0 + u1 * v1 == 0 else "u∥v"), q
        assert (u0 * v0 + u1 * v1 == 0) != (u0 * v1 - u1 * v0 == 0)


def test_27_14_lines_take_many_directions_and_the_numbers_decide():
    draws = _draws("geo_tangent_27_14", ("core",))
    slopes, horizontal = Counter(), 0
    for p in draws:
        q = p.question_template
        px, py, qx, qy, cx, cy, r2 = _ints(q)[:7]
        g = sp.gcd(qx - px, qy - py)
        slopes[((qx - px) // g, (qy - py) // g)] += 1
        horizontal += py == qy
        d2 = sp.Line(sp.Point2D(px, py), sp.Point2D(qx, qy)).distance(sp.Point2D(cx, cy)) ** 2
        assert p.answer == ("tangent" if d2 == r2 else ("secant" if d2 < r2 else "disjoint")), q
        assert max(abs(v) for v in (px, py, qx, qy, cx, cy)) <= 40  # the kernel budget holds at these sizes
    assert len(slopes) == 16 and horizontal < len(draws) // 4, (len(slopes), horizontal)
    assert set(Counter(p.answer for p in draws)) == {"tangent", "secant", "disjoint"}


@pytest.mark.parametrize("name, types", [("geo_incidence_27_2", ("on_circle", "midpoint", "foot")),
                                         ("geo_parallel_perp_27_3", ("angle_invariance",))])
def test_the_other_types_keep_their_questions(name, types):
    """Only the types of D-72 changed: the others keep the original eight titles."""
    for p in _draws(name, types):
        assert "strictly between" not in p.question_template and " or parallel" not in p.question_template
