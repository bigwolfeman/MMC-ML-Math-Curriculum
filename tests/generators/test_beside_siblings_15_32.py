"""Gates for the beside siblings 15.19 (domino region tiling) and 32.13 (span verdict).

Each test fails when the generator breaks the requirement its sibling exists
for (band-15 family file §8 B-1/B-3; band-32 decision-lanes §8 B-11 and
M9-COST-V2). Draws go through ``generate(_rng=Random(seed))`` at difficulty
1.0, the training path's call.
"""
from __future__ import annotations

import random
from collections import Counter, defaultdict
from fractions import Fraction

import pytest

import olympiad_data.generators  # noqa: F401  registers every generator
from olympiad_data.certification.certifier import build_certification_report
from olympiad_data.generators.beside_siblings.combinatorics_15 import (
    canonical_tiling,
    colour_counts,
    region,
)
from olympiad_data.generators.cert_payload import decode_cert_payload
from olympiad_data.generators.registry import GeneratorRegistry
from olympiad_data.traces.strategy import verify_strategy_trace

SEEDS = range(1, 401)


def _draws(stage: str) -> list:
    names = GeneratorRegistry.for_stage(stage, instantiate=False)
    assert names, f"{stage} has no registered generator"
    gen = GeneratorRegistry.get(names[0])
    return [gen.generate(difficulty=1.0, _rng=random.Random(seed)) for seed in SEEDS]


@pytest.fixture(scope="module")
def domino():
    return _draws("15.19")


@pytest.fixture(scope="module")
def span():
    return _draws("32.13")


# ---------------------------------------------------------------- shared


@pytest.mark.parametrize("stage,parent,registry", [
    ("15.19", "15.5", "domino_region_tiling_15_19"),
    ("32.13", "32.11", "span_membership_verdict_32_13"),
])
def test_registered_with_parent(stage, parent, registry):
    names = GeneratorRegistry.for_stage(stage, instantiate=False)
    assert names[0] == registry
    gen = GeneratorRegistry.get(registry)
    assert gen.beside_of == parent
    problem = gen.generate(difficulty=1.0, _rng=random.Random(1))
    assert decode_cert_payload(problem.cert_payload)["beside_of"] == parent
    assert problem.stage == stage


@pytest.mark.parametrize("fixture", ["domino", "span"])
def test_every_draw_certifies_and_trace_validates(fixture, request):
    for problem in request.getfixturevalue(fixture)[:200]:
        report = verify_strategy_trace(tuple(s.content for s in problem.steps))
        assert report.valid, report.errors
        cert = build_certification_report(problem, policy="olympiad_certified")
        assert cert.accepted, (problem.question_template, [(c.id, c.status.name, c.message) for c in cert.checks])
        assert any(c.id.startswith("beside_") and c.status.name == "VERIFIED" for c in cert.checks)


@pytest.mark.parametrize("fixture", ["domino", "span"])
def test_question_determines_answer_and_trace(fixture, request):
    """Same question text -> one answer and one trace (the pretraining contract)."""
    answers, traces = defaultdict(set), defaultdict(set)
    for p in request.getfixturevalue(fixture):
        answers[p.question_template].add(p.answer)
        traces[p.question_template].add(tuple(s.content for s in p.steps))
    assert all(len(v) == 1 for v in answers.values())
    assert all(len(v) == 1 for v in traces.values())


@pytest.mark.parametrize("fixture,labels", [("domino", {"possible", "not possible"}), ("span", {"yes", "no"})])
def test_verdicts_balanced(fixture, labels, request):
    counts = Counter(p.answer for p in request.getfixturevalue(fixture))
    assert set(counts) == labels
    assert max(counts.values()) / sum(counts.values()) <= 0.60, counts


@pytest.mark.parametrize("fixture,minimum", [("domino", 300), ("span", 350)])
def test_instance_space(fixture, minimum, request):
    instances = {repr(decode_cert_payload(p.cert_payload)["instance"]) for p in request.getfixturevalue(fixture)}
    assert len(instances) >= minimum


def test_oracle_refutes_a_flipped_answer(domino, span):
    import dataclasses

    for p in (domino[0], span[0]):
        flipped = {"possible": "not possible", "not possible": "possible", "yes": "no", "no": "yes"}[p.answer]
        bad = dataclasses.replace(p, answer=flipped, symbolic_answer=flipped)
        report = build_certification_report(bad, policy="olympiad_certified")
        assert not report.accepted
        assert any(c.id.startswith("beside_") and c.status.name == "REFUTED" for c in report.checks)


# ---------------------------------------------------------------- 15.19


def test_domino_label_rules(domino):
    """`not possible` only on unequal colour classes; `possible` only with the
    canonical scan's tiling (B-1): never the old `equal counts => possible`."""
    for p in domino:
        d = decode_cert_payload(p.cert_payload)
        removed = tuple(tuple(c) for c in d["removed"])
        cells = region(d["a"], d["b"], removed)
        even, odd = colour_counts(cells)
        if p.answer == "not possible":
            assert even != odd
        else:
            assert even == odd
            tiling = canonical_tiling(cells)
            assert tiling is not None
            assert [[list(c), s] for c, s in tiling] == d["tiling"]


def test_domino_question_states_region(domino):
    for p in domino:
        d = decode_cert_payload(p.cert_payload)
        q = p.question_template
        assert f"0 ≤ x ≤ {d['a']}" in q and f"0 ≤ y ≤ {d['b']}" in q
        for x, y in d["removed"]:
            assert f"({x}, {y})" in q
        assert "black" not in q and "white" not in q


def test_domino_scan_rejects_a_known_untileable_balanced_region():
    # NONE-LANES-1 §3: a balanced region with no tiling; the scan must not claim one.
    cells = {(0, 0), (0, 3)}
    assert colour_counts(cells) == (1, 1)
    assert canonical_tiling(cells) is None


# ---------------------------------------------------------------- 32.13


def test_span_keeps_dependent_yes_draws(span):
    """B-11: the sibling exists to keep dependent "yes" draws (M9-COST-V2)."""
    branches = Counter(decode_cert_payload(p.cert_payload)["branch"] for p in span)
    assert branches["det=0,on"] >= 60 and branches["det=0,off"] >= 120 and branches["det≠0"] >= 60, branches
    for p in span:
        d = decode_cert_payload(p.cert_payload)
        c1, c2, t = d["c1"], d["c2"], d["target"]
        det = c1[0] * c2[1] - c1[1] * c2[0]
        in_span = det != 0 or c1[0] * t[1] - c1[1] * t[0] == 0
        assert p.answer == ("yes" if in_span else "no")
        if p.answer == "yes":
            s, u = (Fraction(w) for w in d["witness"])
            assert [s * c1[i] + u * c2[i] for i in range(2)] == t


def test_span_answer_is_a_bare_verdict(span):
    assert {p.answer for p in span} == {"yes", "no"}
    for p in span:
        assert "," not in p.answer and "=" not in p.answer


# ---------------------------------------------------------------- 512 ceiling


def _formatted(problem, seed):
    from olympiad_data.core.formatter import ProblemFormatter
    from olympiad_data.language import create_spinner

    spun = create_spinner(seed=seed).spin_problem(problem)
    return ProblemFormatter().format(spun).text


@pytest.mark.parametrize("stage", ["15.19", "32.13"])
def test_dsl_record_fits_512_under_both_tokenizers(stage):
    transformers = pytest.importorskip("transformers")
    from olympiad_data.core.tokenizer import create_special_tokens_dict

    counters = []
    try:
        sc = transformers.AutoTokenizer.from_pretrained("bigcode/starcoder2-15b")
        sc.add_special_tokens(create_special_tokens_dict())
        counters.append(("starcoder2", sc))
        sm = transformers.AutoTokenizer.from_pretrained("HuggingFaceTB/SmolLM2-135M")
        sm.add_special_tokens(create_special_tokens_dict())
        counters.append(("smollm2", sm))
    except Exception as exc:  # no cached tokenizer on this machine
        pytest.skip(f"tokenizer unavailable: {exc}")
    gen = GeneratorRegistry.get(GeneratorRegistry.for_stage(stage, instantiate=False)[0])
    for seed in SEEDS:
        text = _formatted(gen.generate(difficulty=1.0, _rng=random.Random(seed)), seed)
        for name, tok in counters:
            n = len(tok(text, add_special_tokens=False)["input_ids"]) + 1
            assert n <= 512, (stage, seed, name, n)
