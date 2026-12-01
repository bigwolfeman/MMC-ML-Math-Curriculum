"""77.6 derives the difference quotient with no fused rational arithmetic.

2026-09-03. Every miss on the live d512 run's certified holdout for this stage
was in one fused step: the sum of a polynomial's term values over mixed
denominators, done in one jump at the end of the ``eval:`` line
(``343/32+147/16−7+2=481/32``, where 477/32 is right; the slip is −7 scaled to
−220/32 instead of −224/32). One graded-correct sample reached the gold answer
through two cancelling errors of 40/64, so the answer was not being read off
the scratchpad at all. These tests pin the honest shape:

* the sample points are derived on the page (``x+h=−2+1/4=−7/4``);
* a rational sample point's evaluation carries the terms over their least
  common denominator and the unreduced numerator sum before the total, and
  an integer point's evaluation does not (that step would restate the terms);
* the quotient line converts to a common denominator before subtracting,
  writes division by a fraction as the reciprocal product, and reduces last;
* each ``=`` in every chain is one arithmetic transformation, checked by
  recomputing the chain link by link with Fractions;
* the trace SHAPE is a function of (rule, x, h), which the question states;
* the instance stays inside the shape-keyed step policy that fits the
  512-token ceiling.
"""
from __future__ import annotations

import base64
import json
import math
import random
import re
from fractions import Fraction

import olympiad_data.generators  # noqa: F401  registers every generator
import olympiad_data.generators.verified_goal_breadth_c3 as c3
from olympiad_data.generators.registry import GeneratorRegistry

STAGE = "77.6"
MINUS = "−"
_FRAC = re.compile(rf"^{MINUS}?\d+(?:/\d+)?$")
_TERM_SPLIT = re.compile(rf"(?<=[\d)])(?=[+{MINUS}])")
_POINTS = re.compile(rf"^eval: (.+)$")
_EVAL = re.compile(rf"^eval: f\(([^)]+)\)=(.+)$")
_QUOT = re.compile(r"^eval: D=(.+)$")
_OVER_LCD = re.compile(rf"^{MINUS}?\d+/(\d+)(?:[+{MINUS}]\d+/\1)*$")


def _gen():
    return GeneratorRegistry.get(GeneratorRegistry.for_stage(STAGE, instantiate=False)[0])


def _draw(seed: int):
    problem = _gen().generate(_rng=random.Random(seed))
    data = json.loads(base64.urlsafe_b64decode(problem.cert_payload[4:]))
    return problem, data["checks"][0], tuple(step.content for step in problem.steps)


def _frac(text: str) -> Fraction:
    return Fraction(text.replace(MINUS, "-"))


_SUPERSCRIPTS = {"²": "**2", "³": "**3", "⁴": "**4"}
_INT = re.compile(r"\d+")


def _value(link: str) -> Fraction:
    """Exact value of one chain link written in trace notation.

    ``3·(−5/2)³−3·(−5/2)²−2·(−5/2)−1`` and ``(−514/32)·2`` both evaluate; every
    integer literal becomes a Fraction first so ``/`` is exact division.
    """
    text = link.replace(MINUS, "-").replace("·", "*")
    for glyph, power in _SUPERSCRIPTS.items():
        text = text.replace(glyph, power)
    text = _INT.sub(lambda m: f"F({m.group(0)})", text)
    return eval(text, {"__builtins__": {}}, {"F": Fraction})  # noqa: S307 trace notation only


def _split_chain(text: str) -> list[str]:
    """Split on ``=`` outside parentheses, keeping ``(a−b)/c`` links whole."""
    links, depth, current = [], 0, ""
    for ch in text:
        if ch == "(":
            depth += 1
        elif ch == ")":
            depth -= 1
        if ch == "=" and depth == 0:
            links.append(current)
            current = ""
        else:
            current += ch
    links.append(current)
    return links


def _computational_draws(seeds):
    for seed in seeds:
        problem, check, lines = _draw(seed)
        if check.get("undefined"):
            continue
        yield problem, check, lines


def _points(check):
    x, h = Fraction(*check["x"]), Fraction(*check["h"])
    rule = check["rule"]
    if rule == "forward":
        return x + h, x, h
    if rule == "backward":
        return x, x - h, h
    return x + h, x - h, 2 * h


def _coef(c) -> Fraction:
    return Fraction(*c) if isinstance(c, list) else Fraction(c)


def _poly_eval(poly, x: Fraction) -> Fraction:
    return sum(_coef(c) * x ** k for k, c in enumerate(poly))


def test_trace_shape_is_fixed_by_rule_x_and_h():
    for problem, check, lines in _computational_draws(range(400)):
        left, right, scale = _points(check)
        body = [line for line in lines if line.startswith(("rw:", "eval:", "gate:"))]
        assert body[0].startswith("rw: f(x)=")
        assert body[1].startswith("eval: x")
        assert body[2].startswith(f"eval: f({str(left).replace('-', MINUS)})=")
        assert body[3].startswith(f"eval: f({str(right).replace('-', MINUS)})=")
        assert body[4].startswith("eval: D=")
        assert len(body) == 5, body
        rule = check["rule"]
        expected_points = {"forward": ["x+h="], "backward": [f"x{MINUS}h="],
                           "centered": ["x+h=", f"x{MINUS}h=", "2h="]}[rule]
        facts = body[1][len("eval: "):].split("; ")
        assert [f[:4 if f.startswith("x") else 3] for f in facts] == expected_points, body[1]


def test_sample_points_are_derived_from_x_and_h():
    for _, check, lines in _computational_draws(range(400)):
        x, h = Fraction(*check["x"]), Fraction(*check["h"])
        left, right, scale = _points(check)
        facts = next(l for l in lines if l.startswith("eval: x"))[len("eval: "):].split("; ")
        for fact in facts:
            name, _, chain = fact.partition("=")
            links = chain.split("=")
            if name == "2h":
                assert links == [str(scale).replace("-", MINUS)]
                continue
            operand = h if name == "x+h" else -h
            expect = (x + operand)
            assert len(links) == 2 and _value(links[0]) == expect == _frac(links[1]), fact


def test_each_evaluation_chain_is_one_operation_per_link():
    """substituted = term values [= terms over LCD = numerator sum] = total."""
    rational_seen = integer_seen = 0
    for _, check, lines in _computational_draws(range(400)):
        poly = check["poly"]
        for line in lines:
            m = _EVAL.fullmatch(line)
            if not m:
                continue
            point = _frac(m.group(1))
            links = _split_chain(m.group(2))
            value = _poly_eval(poly, point)
            for link in links:
                assert _value(link) == value, (line, link)
            assert _FRAC.fullmatch(links[-1]), ("chain ends on the reduced total", line)
            assert len(set(links)) == len(links), ("no link restates its neighbour", line)
            if point.denominator == 1:
                integer_seen += 1
                assert not any("/" in link for link in links[1:]), (
                    "integer point must not carry a common-denominator step", line)
                continue
            rational_seen += 1
            term_denominators = {_frac(t.lstrip("+")).denominator
                                 for t in _TERM_SPLIT.split(links[1])}
            lcd = max(term_denominators)
            if lcd == 1:  # every term value is an integer: nothing to convert
                assert len(links) <= 3, line
                continue
            over = next((i for i, l in enumerate(links) if _OVER_LCD.fullmatch(l)
                         and int(_OVER_LCD.fullmatch(l).group(1)) == lcd), None)
            assert over is not None, ("terms over the LCD must appear", line)
            assert all(lcd % d == 0 for d in term_denominators), line
            # what follows the LCD link is the unreduced numerator sum over
            # that lcd, or the total itself when the sum is already reduced
            if over + 1 < len(links):  # a single term already over the lcd IS the total
                after = links[over + 1]
                assert re.fullmatch(rf"{MINUS}?\d+/{lcd}", after) or after == links[-1], line
    assert rational_seen > 100 and integer_seen > 100, (rational_seen, integer_seen)


def test_quotient_line_flips_before_it_reduces():
    """(f_l−f_r)/s [= converted] = (Δ)/s or (Δ)·(1/s) = raw = reduced."""
    flips = conversions = 0
    for problem, check, lines in _computational_draws(range(400)):
        poly = check["poly"]
        left, right, scale = _points(check)
        f_left, f_right = _poly_eval(poly, left), _poly_eval(poly, right)
        value = (f_left - f_right) / scale
        assert problem.answer == "D=" + str(value)
        line = next(l for l in lines if l.startswith("eval: D="))
        links = _split_chain(line[len("eval: D="):])
        for link in links:
            assert _value(link) == value, (line, link)
        assert _FRAC.fullmatch(links[-1]) and _frac(links[-1]) == value, line
        assert len(set(links)) == len(links), ("no link restates its neighbour", line)
        # first link: the two evaluations exactly as their eval lines ended
        head = links[0]
        assert head.startswith(f"({str(f_left).replace('-', MINUS)}{MINUS}"), line
        if f_left.denominator != f_right.denominator:
            conversions += 1
            lcd = max(f_left.denominator, f_right.denominator)
            inner = links[1][1:links[1].index(")/")]
            assert inner.count(f"/{lcd}") == 2, ("both sides over the LCD before subtracting", line)
        if scale.denominator != 1:
            flips += 1
            flip = 1 / scale
            flip_txt = str(flip).replace("-", MINUS)
            flip_txt = f"({flip_txt})" if flip < 0 else flip_txt
            assert any(link.endswith(f"·{flip_txt}") for link in links), ("reciprocal flip", line)
        if scale == 1:  # dividing by 1 is not a step: the difference is the value
            assert len(links) <= 3 and "·" not in line, line
            continue
        # The unreduced product/quotient precedes the reduced value; when the
        # two are the same text the link is deduped, so the value itself must
        # already carry the denominator the flip/division produces.
        lcd = f_left.denominator * f_right.denominator // math.gcd(
            f_left.denominator, f_right.denominator)
        expect_den = lcd * ((1 / scale).denominator if scale.denominator != 1 else abs(scale.numerator))
        raw = links[-2] if _FRAC.fullmatch(links[-2]) else None
        raw_den = (int(raw.split("/")[1]) if "/" in raw else 1) if raw else value.denominator
        assert raw_den == expect_den, (line, raw, expect_den)
    assert flips > 50 and conversions > 50, (flips, conversions)


def test_instance_follows_the_shape_keyed_step_policy():
    shapes = set()
    for _, check, _ in _computational_draws(range(3000)):
        poly, rule = check["poly"], check["rule"]
        x, h = Fraction(*check["x"]), Fraction(*check["h"])
        cubic = len(poly) == 4
        assert abs(x) <= c3.FD_X_BOUND
        assert h.denominator in c3.FD_H_DENOMS[(cubic, rule == "centered")], (poly, rule, h)
        shapes.add((cubic, rule, h.denominator))
    assert (True, "forward", 2) in shapes and (True, "backward", 2) in shapes
    assert (False, "centered", 2) in shapes and (False, "forward", 4) in shapes
    assert (True, "centered", 1) in shapes


def test_answers_stay_rich():
    counts: dict[str, int] = {}
    for problem, _, _ in _computational_draws(range(1500)):
        counts[problem.answer] = counts.get(problem.answer, 0) + 1
    assert len(counts) >= 150 and max(counts.values()) / sum(counts.values()) < 0.15, len(counts)
