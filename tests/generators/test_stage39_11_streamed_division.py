"""39.11 streams polynomial long division one quotient coefficient per step.

2026-09-01. The stage used to print the whole quotient on a single ``eval:``
line, low-endian, and then "check" it by restating f. With g linear the
quotient is a recurrence (invert lead(g), then each coefficient from the
running remainder above it), and low-endian order put the LAST computed
coefficient FIRST -- the model had to finish the whole chain in hidden state
before emitting its first output token, and nothing in the trace let it stream
the computation through its own tokens. These tests pin the streamed shape:

* the trace SHAPE is a function of (deg f, deg g), which the question states,
  so it is question-determined (the pretraining contract);
* every quotient coefficient is derived on an ``eval:`` line, in computation
  order (highest degree first), BEFORE the ``rw:`` line collects them;
* the running remainder on each ``sub:`` line is the true remainder after that
  step, and the last one trims to the certified remainder;
* the check multiplies q·g out term by term and lands on f;
* the trace body is not constant across seeds.
"""
from __future__ import annotations

import base64
import json
import random
import re

import olympiad_data.generators.abstract_algebra  # noqa: F401
from olympiad_data.generators.registry import GeneratorRegistry
from olympiad_data.mathlib import polynomials_mod as poly

STAGE = "39.11"
_TUPLE = re.compile(r"\((-?\d+(?:,-?\d+)*)\)")
_EVAL_Q = re.compile(r"^eval: deg (\d+): q_(\d+)=(\d+)·(\d+)=(\d+)≡(\d+)$")
_SUB = re.compile(r"^sub: (\d+)(?:x(?:\^(\d+))?)?·g=(\([\d,]+\))≡(\([\d,]+\)) → r=(\([\d,]+\))$")


def _gen():
    return GeneratorRegistry.get(GeneratorRegistry.for_stage(STAGE, instantiate=False)[0])


def _draw(seed: int):
    problem = _gen().generate(_rng=random.Random(seed))
    data = json.loads(base64.urlsafe_b64decode(problem.cert_payload[4:]))
    lines = tuple(step.content for step in problem.steps)
    return problem, data, lines


def _tuple(text: str) -> tuple[int, ...]:
    return tuple(int(v) for v in _TUPLE.fullmatch(text).group(1).split(","))


def test_trace_shape_is_fixed_by_the_degrees_the_question_states():
    for seed in range(200):
        _, data, lines = _draw(seed)
        deg_f, deg_g = len(data["f"]) - 1, len(data["g"]) - 1
        ops = tuple(line.split(":", 1)[0] for line in lines)
        pairs = deg_f - deg_g + 1
        expected = ("given", "goal", "route", "eval") + ("eval", "sub") * pairs + (
            "rw", "rw", "eval", "check", "gate", "answer",
        )
        assert ops == expected, (seed, ops)


def test_every_quotient_coefficient_is_derived_in_computation_order_before_it_is_collected():
    for seed in range(200):
        problem, data, lines = _draw(seed)
        p, f, g = data["p"], tuple(data["f"]), tuple(data["g"])
        div = poly.long_division(f, g, p)
        inv = div.lead_g_inv
        assert lines[3] == (
            f"eval: lead(g)={div.lead_g}, inv({div.lead_g})={inv} [{div.lead_g}·{inv}={div.lead_g * inv}≡1]"
        )
        assert (div.lead_g * inv) % p == 1

        evals = [m for m in (_EVAL_Q.match(line) for line in lines) if m]
        assert len(evals) == len(div.steps)
        shifts = [int(m.group(2)) for m in evals]
        assert shifts == sorted(shifts, reverse=True), "must stream highest degree first"
        for m, step in zip(evals, div.steps):
            deg, shift, lead, inv_used, raw, coeff = (int(v) for v in m.groups())
            assert (shift, lead, inv_used, coeff) == (step.shift, step.lead, inv, step.coeff)
            assert raw == lead * inv and raw % p == coeff
            assert deg == shift + poly.degree(g, p)

        rw_q = next(line for line in lines if line.startswith("rw: q="))
        assert lines.index(rw_q) > lines.index(evals[-1].string)
        assert _tuple(rw_q.split("=", 1)[1].split(" →")[0]) == div.quotient_padded


def test_running_remainder_chain_is_the_true_remainder_at_every_step():
    for seed in range(200):
        _, data, lines = _draw(seed)
        p, f, g = data["p"], tuple(data["f"]), tuple(data["g"])
        div = poly.long_division(f, g, p)
        subs = [m for m in (_SUB.match(line) for line in lines) if m]
        assert len(subs) == len(div.steps)
        running = f
        for m, step in zip(subs, div.steps):
            coeff, exp, raw, reduced, after = m.groups()
            shift = 0 if exp is None and "x" not in m.group(0).split("·g")[0] else (1 if exp is None else int(exp))
            assert (int(coeff), shift) == (step.coeff, step.shift)
            raw_t, reduced_t, after_t = _tuple(raw), _tuple(reduced), _tuple(after)
            assert len(raw_t) == len(reduced_t) == len(after_t) == len(f), "fixed width"
            assert raw_t == step.raw_subtractor
            assert reduced_t == tuple(v % p for v in raw_t)
            assert after_t == tuple((a - b) % p for a, b in zip(running, reduced_t))
            running = after_t
        assert poly.normalize(running, p) == div.remainder
        rw_r = next(line for line in lines if line.startswith("rw: r="))
        assert _tuple(rw_r.split("=", 1)[1].split(" →")[0]) == div.remainder


def test_check_multiplies_q_g_out_term_by_term_and_lands_on_f():
    for seed in range(200):
        _, data, lines = _draw(seed)
        p, f, g = data["p"], tuple(data["f"]), tuple(data["g"])
        div = poly.long_division(f, g, p)
        expansion = next(line for line in lines if line.startswith("eval: q·g="))
        body = expansion[len("eval: q·g="):]
        lhs, terms, tail = body.split("=")
        assert lhs == f"{_ct(div.quotient)}·{_ct(g)}"
        term_lists = [[int(v) for v in part.split("+")] for part in terms[1:-1].split(",")]
        assert tuple(tuple(t) for t in term_lists) == poly.convolution_terms(div.quotient, g)
        pre, post = tail.split("≡")
        assert _tuple(pre) == tuple(sum(t) for t in term_lists)
        assert _tuple(post) == tuple(v % p for v in _tuple(pre))
        check = next(line for line in lines if line.startswith("check:"))
        assert check.endswith(f"≡{_ct(f)}=f ✓"), check


def _ct(coeffs) -> str:
    return "(" + ",".join(str(c) for c in coeffs) + ")"


def test_trace_body_is_not_constant_across_seeds():
    bodies = {"\n".join(_draw(seed)[2][3:-1]) for seed in range(60)}
    assert len(bodies) >= 50, len(bodies)
