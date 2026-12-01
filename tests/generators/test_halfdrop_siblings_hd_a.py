"""Gates for the HD-A half-drop siblings 15.20, 16.25, 32.14, 25.21, 25.22.

Each sibling replaces a tool lane whose admission predicate dropped more than
half of the old stage's draws (maintainer ruling 2026-09-27, lint L66 / REVIEW-2
M-14). The tests fail when a generator brings back the cause of the old bad
draws: an answer that equals a question number (15.2), a template that does not
name the zero term (16.15), wording that differs by outcome (32.8), a template
that does not state the equation (25.12), a question that prints N (25.14).
Draws go through ``generate(difficulty=1.0, _rng=Random(seed))``, the training
path's call.
"""
from __future__ import annotations

import dataclasses
import math
import re
from collections import Counter, defaultdict
import random

import pytest

import olympiad_data.generators  # noqa: F401  registers every generator
from olympiad_data.certification.certifier import build_certification_report
from olympiad_data.generators.beside_siblings.halfdrop_hd_a import (
    EUCLID_PRIMES,
    REGULAR_PAIRS,
    VIETA_PAIRS,
)
from olympiad_data.generators.cert_payload import decode_cert_payload
from olympiad_data.generators.registry import GeneratorRegistry
from olympiad_data.traces.strategy import verify_strategy_trace

SEEDS = range(1, 401)
STAGES = {
    "15.20": ("15.2", "regular_graph_handshake_15_20"),
    "16.25": ("16.15", "zero_term_square_16_25"),
    "32.14": ("32.8", "inverse_or_singular_32_14"),
    "25.21": ("25.12", "vieta_root_flip_25_21"),
    "25.22": ("25.14", "euclid_witness_25_22"),
}
MINUS = "−"
_NUM = re.compile(r"(?<![\w.])\d{1,3}(?:,\d{3})+(?!\d)|(?<![\w.,])\d+(?!\d)")


def _nums(text: str) -> list[int]:
    return [int(m.group(0).replace(",", "")) for m in _NUM.finditer(text)]


def _int(answer: str) -> int:
    return int(answer.replace(",", "").replace(MINUS, "-"))


@pytest.fixture(scope="module")
def draws():
    out = {}
    for stage, (_, registry) in STAGES.items():
        gen = GeneratorRegistry.get(registry)
        out[stage] = [gen.generate(difficulty=1.0, _rng=random.Random(seed)) for seed in SEEDS]
    return out


def _data(problem) -> dict:
    return decode_cert_payload(problem.cert_payload)


# ------------------------------------------------------------------ shared


@pytest.mark.parametrize("stage", list(STAGES))
def test_registered_with_parent(stage):
    parent, registry = STAGES[stage]
    assert GeneratorRegistry.for_stage(stage, instantiate=False) == [registry]
    gen = GeneratorRegistry.get(registry)
    assert gen.beside_of == parent
    problem = gen.generate(difficulty=1.0, _rng=random.Random(1))
    assert problem.stage == stage and _data(problem)["beside_of"] == parent


@pytest.mark.parametrize("stage", list(STAGES))
def test_every_draw_certifies_and_trace_validates(stage, draws):
    for problem in draws[stage][:200]:
        report = verify_strategy_trace(tuple(s.content for s in problem.steps))
        assert report.valid, report.errors
        cert = build_certification_report(problem, policy="olympiad_certified")
        assert cert.accepted, (problem.question_template, [(c.id, c.status.name, c.message) for c in cert.checks])
        assert any(c.id.startswith("beside_") and c.status.name == "VERIFIED" for c in cert.checks)


@pytest.mark.parametrize("stage", list(STAGES))
def test_oracle_refutes_a_wrong_answer(stage, draws):
    for problem in draws[stage][:40]:
        wrong = {"singular": "[[1, 0], [0, 1]]", "no solution": "(1, 0)"}.get(problem.answer)
        if wrong is None:
            wrong = f"{_int(problem.answer) + 1:,}" if problem.answer[:1].isdigit() else "singular"
        bad = dataclasses.replace(problem, answer=wrong, symbolic_answer=wrong)
        report = build_certification_report(bad, policy="olympiad_certified")
        assert not report.accepted
        assert any(c.id.startswith("beside_") and c.status.name == "REFUTED" for c in report.checks)


@pytest.mark.parametrize("stage", list(STAGES))
def test_question_determines_answer_and_trace(stage, draws):
    """The pretraining contract: one question, one answer, one trace."""
    answers, traces = defaultdict(set), defaultdict(set)
    for p in draws[stage]:
        answers[p.question_template].add(p.answer)
        traces[p.question_template].add(tuple(s.content for s in p.steps))
    assert all(len(v) == 1 for v in answers.values())
    assert all(len(v) == 1 for v in traces.values())


@pytest.mark.parametrize("stage", list(STAGES))
def test_no_numeric_answer_is_printed_in_the_question(stage, draws):
    """A value answer never appears in the question as a number; a pair or
    matrix answer never appears as text."""
    for p in draws[stage]:
        q = p.question_template
        if re.fullmatch(r"[\d,]+", p.answer):
            assert _int(p.answer) not in _nums(q), (q, p.answer)
        elif p.answer not in ("singular", "no solution"):
            assert p.answer not in q, (q, p.answer)


@pytest.mark.parametrize("stage,minimum", [("15.20", 300), ("16.25", 350), ("32.14", 350), ("25.21", 90), ("25.22", 340)])
def test_instance_space(stage, minimum, draws):
    instances = {repr(_data(p)["instance"]) for p in draws[stage]}
    assert len(instances) >= minimum, len(instances)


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


# ------------------------------------------------------------------ 15.20


def test_regular_pool_has_no_copy_degree():
    """strategy.md §8 B-10: degree 0 answers 0 and degree 2 answers the vertex
    count; degree 1 answers v/2. The pool starts at degree 3 and holds exactly
    the (v, d) that a simple graph realizes."""
    assert min(d for _, d in REGULAR_PAIRS) == 3
    assert (29, 3) not in REGULAR_PAIRS and (30, 29) in REGULAR_PAIRS and (5, 4) in REGULAR_PAIRS
    for v, d in REGULAR_PAIRS:  # each pair is realized: the circulant on Z_v is d-regular
        nbrs = [{(i + k) % v for k in range(1, d // 2 + 1)} | {(i - k) % v for k in range(1, d // 2 + 1)}
                | ({(i + v // 2) % v} if d % 2 else set()) for i in range(v)]
        assert all(len(n) == d and i not in n for i, n in enumerate(nbrs)), (v, d)
        assert all(i in nbrs[j] for i in range(v) for j in nbrs[i]), (v, d)


def test_regular_answers_are_the_handshake_value(draws):
    lanes = Counter()
    for p in draws["15.20"]:
        d = _data(p)
        v, deg, e = d["v"], d["d"], d["e"]
        assert v * deg == 2 * e and deg >= 3
        want = {"regular_edges": e, "regular_vertices": v, "regular_degree": deg}[p.problem_type]
        assert _int(p.answer) == want
        shown = set(_nums(p.question_template))
        assert want not in shown and len(shown & {v, deg, e}) == 2, p.question_template
        lanes[p.problem_type] += 1
    assert set(lanes) == {"regular_edges", "regular_vertices", "regular_degree"}


# ------------------------------------------------------------------ 16.25


def test_zero_term_named_and_domain_stated(draws):
    """diophantine.md §8 B-E2: every template names the zero term and the domain."""
    for p in draws["16.25"]:
        d = _data(p)
        q = p.question_template
        assert f"{d['zero']}=0" in q and "x^2+y^2=" in q and "natural" in q, q
        other = "x" if d["zero"] == "y" else "y"
        assert f"{other}=0" not in q


def test_zero_term_answers(draws):
    kinds = Counter()
    for p in draws["16.25"]:
        d = _data(p)
        n, r = d["n"], math.isqrt(d["n"])
        if r * r == n:
            assert p.answer == (f"({r:,}, 0)" if d["zero"] == "y" else f"(0, {r:,})")
            kinds["square"] += 1
        else:
            assert p.answer == "no solution"
            kinds["non_square"] += 1
    assert min(kinds.values()) / sum(kinds.values()) >= 0.4, kinds


def test_zero_term_size_does_not_tell_the_verdict(draws):
    """Non-squares are drawn between r^2 and (r+1)^2, so the median n of the two
    outcomes is close: a size threshold cannot read the verdict."""
    sq = sorted(_data(p)["n"] for p in draws["16.25"] if p.answer != "no solution")
    ns = sorted(_data(p)["n"] for p in draws["16.25"] if p.answer == "no solution")
    med = lambda xs: xs[len(xs) // 2]  # noqa: E731
    assert 0.6 < med(sq) / med(ns) < 1.6, (med(sq), med(ns))


# ------------------------------------------------------------------ 32.14


def _masked(q: str) -> str:
    return re.sub(r"[\d−-]+", "#", q)


def test_inverse_one_wording_for_both_outcomes(draws):
    """decision-lanes §8 B-7: the singular and invertible draws share every
    template, so the wording cannot tell the verdict."""
    by = defaultdict(set)
    for p in draws["32.14"]:
        by[p.answer == "singular"].add(_masked(p.question_template))
    assert by[True] == by[False] and len(by[True]) == 5


def test_inverse_answers(draws):
    from fractions import Fraction

    counts = Counter()
    for p in draws["32.14"]:
        (a, b), (c, d) = _data(p)["a"]
        det = a * d - b * c
        if det == 0:
            assert p.answer == "singular"
            counts["singular"] += 1
            continue
        counts["inverse"] += 1
        rows = re.findall(r"\[([^\[\]]+)\]", p.answer)
        inv = [[Fraction(x.replace(MINUS, "-")) for x in r.split(", ")] for r in rows]
        assert [[a * inv[0][0] + b * inv[1][0], a * inv[0][1] + b * inv[1][1]],
                [c * inv[0][0] + d * inv[1][0], c * inv[0][1] + d * inv[1][1]]] == [[1, 0], [0, 1]]
    assert max(counts.values()) / sum(counts.values()) <= 0.6, counts


# ------------------------------------------------------------------ 25.21


def test_vieta_pool_is_every_chain_pair():
    """IMO 1988/6: the solutions with a > b are consecutive chain terms at k = r^2.
    The pool holds every such pair below 10^9 at depth >= 4, and no pair whose
    other root is √k (the depth-3 shortcut the parent excluded)."""
    brute = set()
    for r, big, small, other in VIETA_PAIRS:
        k = r * r
        assert big * big + small * small == k * (big * small + 1)
        assert other == k * small - big and 0 < other < small < big and other != r
        brute.add((big, small))
    assert len(brute) == len(VIETA_PAIRS) == 46


def test_vieta_equation_stated_and_flip_named(draws):
    """proof-machinery.md §8 B-2: every template states (a^2+b^2)/(ab+1)=k and
    names the variable whose root is flipped."""
    for p in draws["25.21"]:
        d = _data(p)
        q = p.question_template
        assert "(a^2+b^2)/(ab+1)=" in q and f"root in {d['var']}" in q, q
        other = "b" if d["var"] == "a" else "a"
        assert f"root in {other}" not in q
        big = d["a"] if d["var"] == "a" else d["b"]
        fixed = d["b"] if d["var"] == "a" else d["a"]
        assert _int(p.answer) == d["k"] * fixed - big < fixed < big
        assert _int(p.answer) != math.isqrt(d["k"])


# ------------------------------------------------------------------ 25.22


def test_euclid_n_never_printed(draws):
    """proof-machinery.md §8 B-12: no template prints N."""
    for p in draws["25.22"]:
        primes = _data(p)["primes"]
        n = math.prod(primes) + 1
        assert _int(p.answer) == n
        assert f"{n}" not in p.question_template.replace(",", "")
        assert sorted(_nums(p.question_template)) == sorted(primes + [1] * (len(_nums(p.question_template)) - len(primes)))
        assert len(set(primes)) == len(primes) and set(primes) <= set(EUCLID_PRIMES)


def test_euclid_trace_multiplies_one_prime_per_line(draws):
    for p in draws["25.22"]:
        primes = _data(p)["primes"]
        evals = [s.content for s in p.steps if s.content.startswith("eval:")]
        assert len(evals) == len(primes)  # len-1 running products, then N
        checks = [s.content for s in p.steps if s.content.startswith("check:")]
        assert len(checks) == len(primes)
