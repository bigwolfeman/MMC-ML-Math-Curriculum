"""Bands 58-62: the question fixes the procedure, the computation alone produces the answer (W-GFIX58, 2026-11-06).

Nine stages broke the pretraining contract on the draws the corpus trains (seeds 1-400, the generator path):

- copies: 59.4 answered the stated k whenever the vertex lay in the interval (328/400), 60.2.1 the stated b
  (400/400), 60.2.2 the stated f(k) with its sign flipped (400/400), 60.4's field b the stated f(0) (400/400);
- objects that do not exist: 61.2.4 counted the edges of non-graphical degree sequences (281/400), 61.4 the orbits
  of fixed-point lists no group action has (250/400);
- unstated rules: 61.3 did not say which n integers are colored (the readings differ on 206/400), 62.2.1 and
  62.2.4 did not say which member of the CRT class x is (400/400).

Each test below fails on the generator before that date (run against the base commit, see the W-GFIX58 evidence),
and the two oracle tests fail on the oracle before it: an integral Burnside average and an even degree sum were
all it checked, so it certified every one of those draws.
"""
from __future__ import annotations

import base64
import itertools
import json
import math
import random
import re

import pytest

import olympiad_data.generators  # noqa: F401  registers every generator
from olympiad_data.certification.oracles import verified_goal as oracle
from olympiad_data.generators.registry import GeneratorRegistry

SEEDS = range(1, 401)
NUMBER = re.compile(r"-?\d+")


def _draws(stage: str):
    name = GeneratorRegistry.for_stage(stage, instantiate=False)[0]
    generator = GeneratorRegistry.get(name)
    # Never pass `problem_type`: the training path draws the `standard` lane only.
    return [generator.generate(_rng=random.Random(seed)) for seed in SEEDS]


def _leaf_args(problem) -> dict:
    data = json.loads(base64.urlsafe_b64decode(problem.cert_payload[4:]).decode("utf-8"))
    return data["leaves"][0]["args"]


# ---------------------------------------------------------------------------------------------------- copies


@pytest.mark.parametrize("stage", ["59.4", "60.2.1", "60.2.2", "60.4"])
def test_no_question_number_is_the_answer(stage):
    """No rule "answer field j = (minus) the i-th number of the question" wins on more than a quarter of the draws.

    The frames carry no digits, so the i-th number of the question is the same given on every draw. The old
    stages scored 82% (59.4: k), 100% (60.2.1: b), 100% (60.2.2: -f(k)) and 100% (60.4: b = f(0)).
    """
    hits: dict = {}
    problems = _draws(stage)
    for problem in problems:
        numbers = [int(x) for x in NUMBER.findall(problem.question_template)]
        for j, field in enumerate(str(problem.answer).split(",")):
            for i, x in enumerate(numbers):
                for sign in (1, -1):
                    if field == str(sign * x):
                        hits[(j, i, sign)] = hits.get((j, i, sign), 0) + 1
    rule, best = max(hits.items(), key=lambda kv: kv[1], default=((None, None, None), 0))
    assert best <= len(problems) // 4, (
        f"{stage}: answer field {rule[0]} equals {'minus ' if rule[2] == -1 else ''}question number {rule[1]} on "
        f"{best}/{len(problems)} draws: the answer is copied, not derived")


def test_59_4_states_no_vertex_value():
    """f is written expanded, so neither the vertex nor its value is a given."""
    for problem in _draws("59.4"):
        args = _leaf_args(problem)
        p, q, lo, hi = args["p"], args["q"], args["lo"], args["hi"]
        assert p % 2 == 0 and p != 0, args
        assert str(problem.answer) == str(min(x * x + p * x + q for x in range(lo, hi + 1)))
        assert "(x-c)" not in problem.question_template and "k=" not in problem.question_template


# ---------------------------------------------------------------------------------------------------- objects


def _graphical(deg) -> bool:
    """Erdos-Gallai."""
    d = sorted(deg, reverse=True)
    if sum(d) % 2:
        return False
    return all(sum(d[:k]) <= k * (k - 1) + sum(min(x, k) for x in d[k:]) for k in range(1, len(d) + 1))


def test_61_2_4_counts_only_edges_of_a_graph():
    """An even-sum sequence is some simple graph's (its edge count is the answer); an odd one has none."""
    for problem in _draws("61.2.4"):
        deg = _leaf_args(problem)["deg"]
        if sum(deg) % 2:
            assert problem.answer == "none", (deg, problem.answer)
        else:
            assert _graphical(deg), f"{deg} is the degree sequence of no simple graph, yet answers {problem.answer}"
            assert problem.answer == str(sum(deg) // 2)


def _fixed_counts(order: int):
    """Every fixed-point list (identity first) of an action of a group of this order on at most 120 points, as a
    set, by brute force over the orbit multiplicities of each orbit type -- a different route from the generator's
    (which draws one) and the oracle's (which solves for them)."""
    lists = set()
    if order in (2, 3):
        for fixed_points in range(121):
            for free in range((120 - fixed_points) // order + 1):
                lists.add((fixed_points + order * free,) + (fixed_points,) * (order - 1))
        return lists
    for cg, c2 in itertools.product(range(25), repeat=2):  # Z4 = <g>: g^2 fixes the orbits of type G/<g^2>
        for free in range((120 - cg - 2 * c2) // 4 + 1):
            lists.add((cg + 2 * c2 + 4 * free, cg, cg + 2 * c2, cg))
    for cg, ca, cb, cc in itertools.product(range(13), repeat=4):  # Z2 x Z2 = {e, a, b, c}
        used = cg + 2 * (ca + cb + cc)
        for free in range(max(0, (120 - used) // 4 + 1)):
            lists.add((used + 4 * free, cg + 2 * ca, cg + 2 * cb, cg + 2 * cc))
    return lists


def test_61_4_lists_the_fixed_points_of_a_real_action():
    actions = {order: _fixed_counts(order) for order in (2, 3, 4)}
    for problem in _draws("61.4"):
        args = _leaf_args(problem)
        fixed, order = tuple(args["fixed"]), args["order"]
        assert len(fixed) == order
        assert fixed in actions[order], f"no action of a group of order {order} fixes {fixed}"
        assert int(problem.answer) * order == sum(fixed)
        assert int(problem.answer) < fixed[0], "every point fixed would make the answer the stated |X|"


# ---------------------------------------------------------------------------------------------------- stated rules


def test_61_3_names_the_colored_set():
    for problem in _draws("61.3"):
        n = _leaf_args(problem)["n"]
        assert "{0,...,n-1}" in problem.question_template, problem.question_template
        assert problem.answer == f"{(n + 1) // 2},{n // 2}"


@pytest.mark.parametrize("stage", ["62.2.1", "62.2.4"])
def test_62_2_x_names_the_least_member_of_the_crt_class(stage):
    for problem in _draws(stage):
        args = json.loads(base64.urlsafe_b64decode(problem.cert_payload[4:]).decode("utf-8"))["leaves"]
        crt, scale = args[0]["args"], args[1]["args"]
        assert "least non-negative CRT solution" in problem.question_template, problem.question_template
        x = next(v for v in range(crt["m1"] * crt["m2"]) if v % crt["m1"] == crt["r1"] and v % crt["m2"] == crt["r2"])
        assert math.gcd(crt["m1"], crt["m2"]) == 1
        want = x * x if stage == "62.2.1" else x * scale["y"]
        assert problem.answer == str(want)


# ---------------------------------------------------------------------------------------------------- the oracle


def _recompute(op: str, args: dict, value) -> list:
    leaf = {"id": "L1", "op": op, "args": args, "value": value}
    surface = " ".join(str(x) for x in re.findall(r"-?\d+", json.dumps(args)))
    problem = type("P", (), {"stage": "61.2.4", "answer": str(value), "question_template": surface, "steps": ()})()
    data = {"substage": "61.2.4", "check_id": "verified_combinatorics_exact", "answer": str(value),
            "surface": surface, "leaves": [leaf], "answer_leaf": "L1"}
    errors, _ = oracle._recompute_verified_goal(problem, data)
    return errors


def test_oracle_refutes_the_edge_count_of_no_graph():
    errors = _recompute("handshake", {"deg": [0, 2, 0, 3, 3]}, 4)  # the old 61.2.4 seed 1: even sum, no graph
    assert any("not graphical" in e for e in errors), errors
    errors = _recompute("handshake", {"deg": [4, 1, 1, 0]}, 3)  # a degree above n - 1: Havel-Hakimi's first exit
    assert any("not graphical" in e for e in errors), errors
    assert _recompute("handshake", {"deg": [1, 3, 1, 1]}, 3) == []  # the star K_{1,3}
    assert _recompute("handshake", {"deg": [1, 2, 0]}, "none") == []  # odd sum: the handshake verdict


def test_oracle_refutes_the_orbit_count_of_no_action():
    errors = _recompute("burnside", {"fixed": [114, 102, 97, 11], "order": 4}, 81)  # the old 61.4 seed 1
    assert any("no action" in e for e in errors), errors
    assert _recompute("burnside", {"fixed": [73, 1, 9, 1], "order": 4}, 21) == []  # Z4: 1 fixed, 4 pairs, 16 free
    assert _recompute("burnside", {"fixed": [10, 4, 2, 0], "order": 4}, 4) == []  # Z2xZ2 (no Z4 lists it)
    assert _recompute("burnside", {"fixed": [19, 12, 17], "order": 3}, 16) != []  # g and g^2 fix different sets
