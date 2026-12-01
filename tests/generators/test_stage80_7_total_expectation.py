"""Stage 80.7 (total expectation): every ``=`` is one operation.

2026-09-04. The live d512 run sat on 80.7 for 318k steps at a 0.5-0.8 holdout
plateau while 80.4-80.6 graduated in 800-2,000 steps. Every logged miss was in
the final sum, which fused a common-denominator conversion, the numerator sum
and a reduction into one link (``9/32−5/32+25/8+15/4=107/16``, gold 7). The
products line fused multiply-and-reduce the same way on 35% of terms. Same
defect as 77.6, same repair: this file pins the repaired shape.

The evaluator below reads every chain link back as an exact Fraction and
checks the links are equal AND adjacent links differ, so a fused step (a link
whose value could only be reached by two operations) and a restated step (a
link equal to its neighbour) both fail. The envelope is pinned too: the
``given:`` line carries the instance and nothing else -- the
``family=verified_measure_80_7`` tag that named the generator in every trace
is gone (the maintainer, 2026-09-04: "we are leaking the meta data into the trace").
"""
from __future__ import annotations

import base64
import collections
import json
import math
import random
import re
from fractions import Fraction

import olympiad_data.generators  # noqa: F401  registers every generator
from olympiad_data.generators.registry import GeneratorRegistry

STAGE = "80.7"
MINUS = "−"
_INT = re.compile(r"\d+")
_GATE = re.compile(r"^gate: Σp_i=(.+)$")
_PRODUCTS = re.compile(r"^eval: (\(.+)$")
_SUM = re.compile(r"^eval: E\[X\]=(.+)$")
_OVER_LCD = re.compile(rf"^{MINUS}?\d+/(\d+)(?:[+{MINUS}]\d+/\1)*$")
_SINGLE = re.compile(rf"^{MINUS}?\d+(?:/\d+)?$")


def _gen():
    return GeneratorRegistry.get(GeneratorRegistry.for_stage(STAGE, instantiate=False)[0])


def _draw(seed: int):
    problem = _gen().generate(_rng=random.Random(seed))
    data = json.loads(base64.urlsafe_b64decode(problem.cert_payload[4:]))
    return problem, data, tuple(step.content for step in problem.steps)


def _rat(payload) -> Fraction:
    return Fraction(*payload) if isinstance(payload, list) else Fraction(payload)


def _value(link: str) -> Fraction:
    """Exact value of one chain link written in trace notation."""
    text = link.replace(MINUS, "-").replace("·", "*")
    text = _INT.sub(lambda m: f"F({m.group(0)})", text)
    return eval(text, {"__builtins__": {}}, {"F": Fraction})  # noqa: S307 trace notation only


def _links(chain: str) -> list[str]:
    return chain.split("=")


def _assert_one_op_per_link(chain: str, expected: Fraction) -> list[str]:
    links = _links(chain)
    values = [_value(link) for link in links]
    assert all(v == expected for v in values), (chain, values)
    assert all(a != b for a, b in zip(links, links[1:])), ("a link restates its neighbour", chain)
    return links


def _only(lines, pattern):
    hits = [pattern.match(line) for line in lines if pattern.match(line)]
    assert len(hits) == 1, (pattern.pattern, lines)
    return hits[0].group(1)


def test_envelope_states_the_instance_and_not_the_generator():
    for seed in range(200):
        problem, data, lines = _draw(seed)
        assert lines[0] == f"given: {data['surface']}", lines[0]
        assert not any("family=" in line for line in lines), lines
        assert data["surface"] in problem.question_template


def test_weight_gate_sums_the_numerators_then_reduces():
    saw_lcd = saw_no_lcd = False
    for seed in range(300):
        _, data, lines = _draw(seed)
        weights = [_rat(part["p"]) for part in data["checks"][0]["parts"]]
        links = _assert_one_op_per_link(_only(lines, _GATE), Fraction(1))
        lcd = 1
        for w in weights:
            lcd = lcd * w.denominator // math.gcd(lcd, w.denominator)
        # Weights are w_i/total, but Fraction reduces them (2/4 -> 1/2), so
        # the chain converts when the reduced denominators differ, then shows
        # the unreduced ``n/n`` before ``1``.
        assert links[-1] == "1" and links[-2] == f"{lcd}/{lcd}", links
        if len({w.denominator for w in weights}) > 1:
            assert len(links) == 4 and _OVER_LCD.match(links[1]), links
            saw_lcd = True
        else:
            assert len(links) == 3, links
            saw_no_lcd = True
    assert saw_lcd and saw_no_lcd


def test_each_product_shows_the_raw_ratio_before_reducing():
    saw_reduce = saw_plain = False
    for seed in range(300):
        _, data, lines = _draw(seed)
        parts = [(_rat(p["p"]), _rat(p["e"])) for p in data["checks"][0]["parts"]]
        terms = _only(lines, _PRODUCTS).split("; ")
        assert len(terms) == len(parts)
        for (p, e), term in zip(parts, terms):
            links = _assert_one_op_per_link(term, p * e)
            assert "·" in links[0]
            raw_d = p.denominator * e.denominator
            raw = links[1].replace(MINUS, "-")
            # The first computed link is the raw ratio, numerator product over
            # denominator product. When that is already reduced it is the last
            # link; otherwise the reduced value follows on its own link.
            if raw_d == 1:
                assert "/" not in raw and len(links) == 2, term
                saw_plain = True
            else:
                assert raw.endswith(f"/{raw_d}"), (term, raw_d)
                if (p * e).denominator == raw_d:
                    assert len(links) == 2, term
                    saw_plain = True
                else:
                    assert len(links) == 3, term
                    saw_reduce = True
    assert saw_reduce and saw_plain


def test_expectation_sum_converts_then_adds_then_reduces():
    saw_lcd = saw_no_lcd = False
    for seed in range(300):
        _, data, lines = _draw(seed)
        check = data["checks"][0]
        products = [_rat(p["p"]) * _rat(p["e"]) for p in check["parts"]]
        total = _rat(check["total"])
        assert sum(products) == total
        links = _assert_one_op_per_link(_only(lines, _SUM), total)
        assert links[0].count("/") == sum(1 for v in products if v.denominator != 1), links[0]
        lcd = 1
        for v in products:
            lcd = lcd * v.denominator // math.gcd(lcd, v.denominator)
        if len({v.denominator for v in products}) > 1:
            # Conversion link: every term over the LCD, in order, then the
            # unreduced numerator sum over the LCD, then the reduced total.
            assert _OVER_LCD.match(links[1]) and links[1].endswith(f"/{lcd}"), links
            assert links[2].replace(MINUS, "-").endswith(f"/{lcd}"), links
            saw_lcd = True
        else:
            # No conversion: the term list goes straight to a single ratio.
            assert all(_SINGLE.match(link) for link in links[1:]), links
            saw_no_lcd = True
        assert links[-1] == str(total).replace("-", MINUS)
    assert saw_lcd and saw_no_lcd


def test_answer_is_not_guessable():
    answers = collections.Counter(_draw(seed)[0].answer for seed in range(1000))
    assert len(answers) >= 150, len(answers)
    assert answers.most_common(1)[0][1] / 1000 < 0.15, answers.most_common(3)
