"""Gates for the bands 24-27 beside siblings 24.16, 25.16, 26.15, 26.16, 27.16.

Each sibling exists for one proof-machinery family requirement (§8 B-3, B-5,
B-7, B-9, B-30/B-31/B-32). The tests fail when a generator breaks it: the
answer is recomputed from the question's own numbers, verdict lanes must draw
both verdicts, and the question must not print the answer. Draws go through
``generate(difficulty=1.0, _rng=Random(seed))``, the training path's call.
"""
from __future__ import annotations

import dataclasses
import math
import random
import re
from collections import Counter, defaultdict

import pytest

import olympiad_data.generators  # noqa: F401  registers every generator
from olympiad_data.certification.certifier import build_certification_report
from olympiad_data.generators.cert_payload import decode_cert_payload
from olympiad_data.generators.registry import GeneratorRegistry
from olympiad_data.traces.strategy import verify_strategy_trace

SEEDS = range(1, 401)
STAGES = {
    "24.16": ("24.12", "triangle_area2_24_16"),
    "25.16": ("25.5", "least_composite_witness_25_16"),
    "26.15": ("26.14", "smallest_prime_factor_26_15"),
    "26.16": ("26.11", "vieta_integer_roots_26_16"),
    "26.18": ("26.12", "vieta_root_flip_26_18"),
    "27.16": ("27.2", "incidence_verdicts_27_16"),
}


def _prime(n: int) -> bool:
    return n >= 2 and all(n % d for d in range(2, math.isqrt(n) + 1))


@pytest.fixture(scope="module")
def draws():
    out = {}
    for stage in STAGES:
        gen = GeneratorRegistry.get(GeneratorRegistry.for_stage(stage, instantiate=False)[0])
        out[stage] = [gen.generate(difficulty=1.0, _rng=random.Random(seed)) for seed in SEEDS]
    return out


def _data(problem) -> dict:
    return decode_cert_payload(problem.cert_payload)


@pytest.mark.parametrize("stage", list(STAGES))
def test_registered_with_parent(stage):
    parent, registry = STAGES[stage]
    assert GeneratorRegistry.for_stage(stage, instantiate=False)[0] == registry
    gen = GeneratorRegistry.get(registry)
    assert gen.beside_of == parent
    problem = gen.generate(difficulty=1.0, _rng=random.Random(1))
    assert problem.stage == stage and _data(problem)["beside_of"] == parent


@pytest.mark.parametrize("stage", list(STAGES))
def test_certifies_at_c2_under_production_policy(stage, draws):
    for problem in draws[stage][:200]:
        assert verify_strategy_trace(tuple(s.content for s in problem.steps)).valid
        report = build_certification_report(problem, policy="olympiad_certified")
        refuted = [(c.id, c.message) for c in report.checks if c.status.name == "REFUTED"]
        assert report.accepted and not refuted, (problem.question_template, refuted)
        assert report.achieved_level.name == "C2_PROOF_LEAF", [(c.id, c.status.name) for c in report.checks]


@pytest.mark.parametrize("stage", list(STAGES))
def test_oracle_refutes_a_wrong_answer(stage, draws):
    problem = draws[stage][0]
    wrong = {"on_circle(P, O)": "¬on_circle(P, O)", "¬on_circle(P, O)": "on_circle(P, O)",
             "foot(F, Q, AB)": "¬foot(F, Q, AB)", "¬foot(F, Q, AB)": "foot(F, Q, AB)",
             "midpoint(M, A, B)": "¬midpoint(M, A, B)", "¬midpoint(M, A, B)": "midpoint(M, A, B)"}
    bad_answer = wrong.get(problem.answer) or {"26.16": "{1, 2}", "26.18": "(1, 2)"}.get(stage) or str(int(problem.answer) + 1)
    bad = dataclasses.replace(problem, answer=bad_answer, symbolic_answer=bad_answer)
    report = build_certification_report(bad, policy="olympiad_certified")
    assert not report.accepted
    assert any(c.id.startswith("beside_") and c.status.name == "REFUTED" for c in report.checks)


@pytest.mark.parametrize("stage", list(STAGES))
def test_question_determines_answer_and_trace(stage, draws):
    answers, traces = defaultdict(set), defaultdict(set)
    for p in draws[stage]:
        answers[p.question_template].add(p.answer)
        traces[p.question_template].add(tuple(s.content for s in p.steps))
    assert all(len(v) == 1 for v in answers.values())
    assert all(len(v) == 1 for v in traces.values())


@pytest.mark.parametrize("stage,minimum", [("24.16", 350), ("25.16", 150), ("26.15", 250), ("26.16", 350), ("26.18", 350), ("27.16", 350)])
def test_instance_space(stage, minimum, draws):
    assert len({repr(_data(p)["instance"]) for p in draws[stage]}) >= minimum


@pytest.mark.parametrize("stage,ceiling", [("24.16", 0.10), ("25.16", 0.25), ("26.15", 0.15), ("26.16", 0.05)])
def test_value_answers_are_not_guessable(stage, ceiling, draws):
    counts = Counter(p.answer for p in draws[stage])
    assert max(counts.values()) / len(draws[stage]) <= ceiling, counts.most_common(3)


def test_incidence_lanes_draw_both_verdicts(draws):
    """B-30, B-31, B-32: 27.2 answered one label per lane on every draw."""
    by_lane = defaultdict(Counter)
    for p in draws["27.16"]:
        by_lane[p.problem_type][p.answer.startswith("¬")] += 1
    assert set(by_lane) == {"incidence_on_circle", "incidence_foot", "incidence_midpoint"}
    for lane, c in by_lane.items():
        share = c[True] / (c[True] + c[False])
        assert 0.35 <= share <= 0.65, (lane, c)


def test_incidence_verdict_recomputed_from_question(draws):
    for p in draws["27.16"]:
        nums = [int(x.replace("−", "-")) for x in re.findall(r"−?\d+", p.question_template.replace("r²", "r"))]
        d = _data(p)
        if p.problem_type == "incidence_on_circle":
            o, pt, r2 = d["o"], d["p"], d["r2"]
            assert sorted(nums) == sorted(o + pt + [r2])
            truth = (pt[0] - o[0]) ** 2 + (pt[1] - o[1]) ** 2 == r2
        elif p.problem_type == "incidence_foot":
            a, b, q, f = d["a"], d["b"], d["q"], d["f"]
            assert sorted(nums) == sorted(a + b + q + f)
            truth = ((f[0] - a[0]) * (b[1] - a[1]) == (f[1] - a[1]) * (b[0] - a[0])
                     and (q[0] - f[0]) * (b[0] - a[0]) + (q[1] - f[1]) * (b[1] - a[1]) == 0)
        else:
            a, b, m = d["a"], d["b"], d["m"]
            assert sorted(nums) == sorted(a + b + m)
            truth = [2 * m[0], 2 * m[1]] == [a[0] + b[0], a[1] + b[1]]
        assert p.answer.startswith("¬") != truth


def test_foot_negatives_fail_each_condition(draws):
    """A ¬foot draw fails on the line test in some draws and on the right angle in others."""
    branches = Counter(_data(p)["branch"] for p in draws["27.16"] if p.problem_type == "incidence_foot")
    assert branches["not_perp"] >= 15 and branches["off_line"] >= 15, branches


def test_least_witness_is_least_and_not_a_parity_or_zero_shortcut(draws):
    """B-5: the answer is THE least n; b odd and k an odd prime, so f(0) and parity never decide it."""
    for p in draws["25.16"]:
        d = _data(p)
        b, k, w = d["b"], d["k"], int(p.answer)
        assert b % 2 == 1 and _prime(k) and k > 2
        values = [n * n + b * n + k for n in range(w + 1)]
        assert all(_prime(v) for v in values[:-1]) and not _prime(values[-1])
    assert len(Counter(p.answer for p in draws["25.16"])) == 6


def test_smallest_prime_factor_not_in_question(draws):
    """B-9: 26.14 printed the factor; the sibling states only N."""
    for p in draws["26.15"]:
        n = _data(p)["n"]
        f = next(d for d in range(2, n) if n % d == 0)
        assert p.answer == str(f)
        nums = re.findall(r"\d[\d,]*", p.question_template)
        assert [x.replace(",", "") for x in nums] == [str(n)]


def test_vieta_roots_not_in_question(draws):
    """B-7: 26.11 printed the roots; the sibling states only the equation."""
    for p in draws["26.16"]:
        r1, r2 = _data(p)["instance"]
        assert p.answer == f"{{{r1}, {r2}}}"
        nums = [x.replace(",", "") for x in re.findall(r"\d[\d,]*", p.question_template.split("$")[1])]
        assert nums == ["2", str(r1 + r2), str(r1 * r2), "0"], p.question_template


def test_area2_question_states_all_three_points(draws):
    """B-3: 24.12 never stated A."""
    for p in draws["24.16"]:
        d = _data(p)
        for name in ("a", "b", "c"):
            x, y = d[name]
            assert f"{name.upper()}=({str(x).replace('-', '−')}, {str(y).replace('-', '−')})" in p.question_template
        assert int(p.answer) > 0


def test_root_flip_pair_is_the_other_root(draws):
    """B-8: the answer is (b, a') with a' the second root of the quadratic in a, 0 <= a' < b."""
    for p in draws["26.18"]:
        d = _data(p)
        a, b, k, c = d["a"], d["b"], d["k"], d["c"]
        assert a * a + b * b - k * a * b == c
        a2 = k * b - a
        assert 0 <= a2 < b < a and a2 * a2 + b * b - k * a2 * b == c
        assert p.answer == f"({b}, {a2})"
        assert f"({a}, {b})" in p.question_template and "(b, a')" in p.question_template


def _formatted(problem, seed):
    from olympiad_data.core.formatter import ProblemFormatter
    from olympiad_data.language import create_spinner

    return ProblemFormatter().format(create_spinner(seed=seed).spin_problem(problem)).text


@pytest.mark.parametrize("stage", list(STAGES))
def test_dsl_record_fits_512_under_both_tokenizers(stage, draws):
    transformers = pytest.importorskip("transformers")
    from olympiad_data.core.tokenizer import create_special_tokens_dict

    counters = []
    try:
        for name in ("bigcode/starcoder2-15b", "HuggingFaceTB/SmolLM2-135M"):
            tok = transformers.AutoTokenizer.from_pretrained(name)
            tok.add_special_tokens(create_special_tokens_dict())
            counters.append((name, tok))
    except Exception as exc:  # no cached tokenizer on this machine
        pytest.skip(f"tokenizer unavailable: {exc}")
    for seed, problem in zip(SEEDS, draws[stage]):
        text = _formatted(problem, seed)
        for name, tok in counters:
            n = len(tok(text, add_special_tokens=False)["input_ids"]) + 1
            assert n <= 512, (stage, seed, name, n)
