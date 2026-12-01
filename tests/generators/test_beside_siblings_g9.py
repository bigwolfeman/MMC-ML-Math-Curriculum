"""Gates for the band-9 beside siblings 9.10-9.16 (foundations-strategy.md §8).

Each test fails when a generator breaks the requirement its sibling exists for:
one template bank for both verdicts, the verdict drawn independently of the
template and balanced (B-1), every value the statement needs stated in the
question (B-2, B-17), a drawn short leg (B-3), generated configurations rather
than tiny tables (B-4, B-5). Draws use ``generate(_rng=Random(seed))`` at
difficulty 1.0, the training path's call.
"""
from __future__ import annotations

import dataclasses
import random
import re
from collections import Counter, defaultdict

import pytest

import olympiad_data.generators  # noqa: F401  registers every generator
from olympiad_data.certification.certifier import build_certification_report
from olympiad_data.generators.cert_payload import decode_cert_payload
from olympiad_data.generators.registry import GeneratorRegistry
from olympiad_data.traces.geometry import verify_geometry_trace

SEEDS = range(1, 401)
STAGES = {
    "9.10": ("9.4", "altitude_claim_9_10", {"valid altitude", "reject altitude claim"}),
    "9.11": ("9.6", "common_height_claim_9_11", {"consistent equal heights", "reject common-height claim"}),
    "9.12": ("9.5", "correspondence_claim_9_12", {"valid correspondence", "reject correspondence"}),
    "9.13": ("9.7", "special_right_claim_9_13", {"valid hypotenuse claim", "reject hypotenuse claim"}),
    "9.14": ("9.3", "isosceles_claim_9_14", {"consistent isosceles angles", "reject isosceles claim"}),
    "9.15": ("9.1", "triangle_claim_9_15", {"valid triangle angles", "reject triangle claim"}),
    "9.16": ("9.2", "parallel_claim_9_16", {"parallel", "not parallel"}),
}


@pytest.fixture(scope="module")
def draws():
    out = {}
    for stage in STAGES:
        gen = GeneratorRegistry.get(GeneratorRegistry.for_stage(stage, instantiate=False)[0])
        out[stage] = [gen.generate(difficulty=1.0, _rng=random.Random(seed)) for seed in SEEDS]
    return out


def _payload(p) -> dict:
    return decode_cert_payload(p.cert_payload)


@pytest.mark.parametrize("stage", list(STAGES))
def test_registered_with_parent(stage):
    parent, registry, _ = STAGES[stage]
    assert GeneratorRegistry.for_stage(stage, instantiate=False)[0] == registry
    gen = GeneratorRegistry.get(registry)
    assert gen.beside_of == parent
    p = gen.generate(difficulty=1.0, _rng=random.Random(1))
    assert p.stage == stage and _payload(p)["beside_of"] == parent


@pytest.mark.parametrize("stage", list(STAGES))
def test_certifies_and_geometry_trace_validates(stage, draws):
    for p in draws[stage][:200]:
        report = verify_geometry_trace(p.steps)
        assert report.valid, report.errors
        cert = build_certification_report(p, policy="olympiad_certified")
        assert cert.accepted, [(c.id, c.status.name, c.message) for c in cert.checks]
        assert cert.achieved_level.name == "C2_PROOF_LEAF"
        assert any(c.id.startswith("beside_") and c.status.name == "VERIFIED" for c in cert.checks)


@pytest.mark.parametrize("stage", list(STAGES))
def test_oracle_refutes_the_other_verdict(stage, draws):
    labels = STAGES[stage][2]
    for p in [d for d in draws[stage] if d.answer in labels][:20]:
        other = next(iter(labels - {p.answer}))
        bad = dataclasses.replace(p, answer=other, symbolic_answer=other)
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


@pytest.mark.parametrize("stage", list(STAGES))
def test_verdict_balanced_and_independent_of_template(stage, draws):
    """B-1: both verdicts under every template, neither above 60%."""
    labels = STAGES[stage][2]
    verdict = [p for p in draws[stage] if p.answer in labels]
    counts = Counter(p.answer for p in verdict)
    assert set(counts) == labels
    assert max(counts.values()) / len(verdict) <= 0.60, counts
    masked = defaultdict(set)
    for p in verdict:
        masked[re.sub(r"\d[\d,]*", "#", p.question_template)].add(p.answer)
    assert all(v == labels for v in masked.values()), {k: v for k, v in masked.items() if v != labels}


@pytest.mark.parametrize("stage,minimum", [("9.10", 250), ("9.11", 300), ("9.12", 300), ("9.13", 300),
                                            ("9.14", 200), ("9.15", 300), ("9.16", 250)])
def test_instance_space(stage, minimum, draws):
    """B-4, B-5: generated configurations, not a table of 4-5 triples."""
    assert len({repr(_payload(p)["instance"]) for p in draws[stage]}) >= minimum


@pytest.mark.parametrize("stage", list(STAGES))
def test_question_states_every_value(stage, draws):
    """B-2, B-17: every number the Lean statement needs is in the question."""
    keys = {"9.10": ("p", "q", "h"), "9.11": ("x", "y"), "9.12": ("b", "e"), "9.13": ("s",),
            "9.14": (), "9.15": (), "9.16": ()}[stage]
    named = {"9.14": {"A": "a", "B": "b", "C": "c"}, "9.15": {"A": "a", "B": "b", "C": "c"},
             "9.16": {"ABC": "t", "DCF": "u"}}.get(stage, {})
    for p in draws[stage]:
        d = _payload(p)
        for key in keys:
            assert f"{d[key]:,}" in p.question_template
        for vertex, key in named.items():  # B-15, B-16: each angle names its vertex
            assert f"\\angle {vertex}={d[key]}°" in p.question_template
        if stage in {"9.11", "9.12"}:
            m, n = d["m"], d["n"]
            assert f"{m}:{n}" in p.question_template
        if stage == "9.13" and d["kind"] == "claim":
            assert f"AB={d['c']:,}" in p.question_template


def test_short_leg_is_drawn(draws):
    """B-3: the unit_short_boundary sibling draws the short leg (old lane: one instance)."""
    legs = {_payload(p)["s"] for p in draws["9.13"] if p.problem_type == "short_leg_sides"}
    assert len(legs) >= 100
    for p in draws["9.13"]:
        if p.problem_type == "short_leg_sides":
            s = _payload(p)["s"]
            assert p.answer == (f"({s:,}, {s:,}√3, {2 * s:,})" if s != 1 else "(1, √3, 2)")


def test_isosceles_reject_needs_both_tests(draws):
    """9.14: a reject draw fails the base-angle test with the sum at 180, or the
    sum test with equal base angles, so neither test alone decides the verdict."""
    kinds = Counter()
    for p in draws["9.14"]:
        d = _payload(p)
        if p.answer == "reject isosceles claim":
            kinds["split base" if d["b"] != d["c"] else "moved apex"] += 1
            assert (d["b"] != d["c"]) != (d["a"] + d["b"] + d["c"] != 180)
        else:
            assert d["b"] == d["c"] and d["a"] + 2 * d["b"] == 180
    assert kinds["split base"] >= 40 and kinds["moved apex"] >= 40, kinds


def test_no_prose_line_in_math_mode(draws):
    """B-12: no `$...$` trace line is a word label."""
    for stage in STAGES:
        for p in draws[stage][:100]:
            for s in p.steps:
                if s.content.startswith("$"):
                    assert not re.search(r"[a-z]{4,}", s.content), s.content


@pytest.mark.parametrize("stage", list(STAGES))
def test_dsl_record_fits_512_under_both_tokenizers(stage):
    transformers = pytest.importorskip("transformers")
    from olympiad_data.core.formatter import ProblemFormatter
    from olympiad_data.core.tokenizer import create_special_tokens_dict
    from olympiad_data.language import create_spinner

    counters = []
    try:
        for name in ("bigcode/starcoder2-15b", "HuggingFaceTB/SmolLM2-135M"):
            tok = transformers.AutoTokenizer.from_pretrained(name)
            tok.add_special_tokens(create_special_tokens_dict())
            counters.append((name, tok))
    except Exception as exc:  # no cached tokenizer on this machine
        pytest.skip(f"tokenizer unavailable: {exc}")
    gen = GeneratorRegistry.get(GeneratorRegistry.for_stage(stage, instantiate=False)[0])
    formatter = ProblemFormatter()
    for seed in SEEDS:
        text = formatter.format(create_spinner(seed=seed).spin_problem(gen.generate(difficulty=1.0, _rng=random.Random(seed)))).text
        for name, tok in counters:
            n = len(tok(text, add_special_tokens=False)["input_ids"]) + 1
            assert n <= 512, (stage, seed, name, n)
