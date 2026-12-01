"""Gates for the wide-instance siblings of the proof-machinery core lanes.

24.17 (24.1), 24.18 (24.3), 24.19 (24.4), 24.20 (24.5), 24.21 (24.7),
25.17 (25.1), 25.18 (25.3), 25.19 (25.7), 25.20 (25.9), 26.17 (26.3).
Requirement: proof-machinery family file §8 B-37 (DIVERSITY-1 H4) plus the
non-blocking B-1, B-2, B-28. Each test fails when a generator breaks the
requirement: a narrowed range, a printed k², a wrong residue pool, a wrong
answer, or a question that forbids the proof.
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
from olympiad_data.traces.strategy import verify_strategy_trace

SEEDS = range(1, 401)

STAGES = {
    # stage: (parent, registry name, minimum distinct instances over seeds 1-400)
    "24.17": ("24.1", "core_square_divisor_24_17", 150),
    "24.18": ("24.3", "core_dependency_lemma_24_18", 150),
    "24.19": ("24.4", "core_rewrite_chain_24_19", 150),
    "24.20": ("24.5", "core_conjunction_bounds_24_20", 150),
    "24.21": ("24.7", "core_forall_even_power_24_21", 100),
    "25.17": ("25.1", "core_minus_one_nonresidue_25_17", 14),
    "25.18": ("25.3", "core_nonresidue_raa_25_18", 43),
    "25.19": ("25.7", "core_parity_product_25_19", 150),
    "25.20": ("25.9", "core_nonresidue_mod89_25_20", 10),
    "26.17": ("26.3", "core_scaled_odd_sum_26_17", 150),
}


@pytest.fixture(scope="module")
def draws():
    out = {}
    for stage, (_, registry, _) in STAGES.items():
        gen = GeneratorRegistry.get(registry)
        out[stage] = [gen.generate(difficulty=1.0, _rng=random.Random(seed)) for seed in SEEDS]
    return out


def _data(p):
    return decode_cert_payload(p.cert_payload)


@pytest.mark.parametrize("stage", sorted(STAGES))
def test_registered_with_parent(stage):
    parent, registry, _ = STAGES[stage]
    names = GeneratorRegistry.for_stage(stage, instantiate=False)
    assert names[0] == registry
    gen = GeneratorRegistry.get(registry)
    assert gen.beside_of == parent
    problem = gen.generate(difficulty=1.0, _rng=random.Random(1))
    assert _data(problem)["beside_of"] == parent and problem.stage == stage


@pytest.mark.parametrize("stage", sorted(STAGES))
def test_certifies_at_c2_and_trace_validates(stage, draws):
    for p in draws[stage][:120]:
        report = verify_strategy_trace(tuple(s.content for s in p.steps))
        assert report.valid, report.errors
        cert = build_certification_report(p, policy="olympiad_certified")
        assert cert.accepted, [(c.id, c.status.name, c.message) for c in cert.checks]
        assert not any(c.status.name == "REFUTED" for c in cert.checks)
        assert cert.achieved_level.name == "C2_PROOF_LEAF", cert.achieved_level


@pytest.mark.parametrize("stage", sorted(STAGES))
def test_oracle_refutes_a_perturbed_answer(stage, draws):
    p = draws[stage][0]
    wrong = re.sub(r"\d+", lambda m: str(int(m.group(0)) + 1), p.answer, count=1)
    assert wrong != p.answer
    report = build_certification_report(dataclasses.replace(p, answer=wrong, symbolic_answer=wrong),
                                        policy="olympiad_certified")
    assert not report.accepted
    assert any(c.id.startswith("beside_") and c.status.name == "REFUTED" for c in report.checks)


@pytest.mark.parametrize("stage", sorted(STAGES))
def test_question_determines_answer_and_trace(stage, draws):
    answers, traces = defaultdict(set), defaultdict(set)
    for p in draws[stage]:
        answers[p.question_template].add(p.answer)
        traces[p.question_template].add(tuple(s.content for s in p.steps))
    assert all(len(v) == 1 for v in answers.values())
    assert all(len(v) == 1 for v in traces.values())


@pytest.mark.parametrize("stage", sorted(STAGES))
def test_instance_space_is_wide(stage, draws):
    """B-37: the old core lanes had 6-12 instances; the siblings reach the B-37 range."""
    instances = {repr(_data(p)["instance"]) for p in draws[stage]}
    assert len(instances) >= STAGES[stage][2], len(instances)
    modal = Counter(p.answer for p in draws[stage]).most_common(1)[0][1] / len(draws[stage])
    assert modal <= 0.2, modal


@pytest.mark.parametrize("stage", ["24.17", "24.18", "24.19", "24.20"])
def test_k_range_and_power_not_printed(stage, draws):
    """k covers [2, 201] (B-37), and k², k³, 4k are computed, never printed (B-28)."""
    ks = {_data(p)["k"] for p in draws[stage]}
    assert min(ks) <= 5 and max(ks) >= 190 and ks <= set(range(2, 202))
    for p in draws[stage]:
        k = _data(p)["k"]
        values = {"24.17": [k * k], "24.18": [k * k], "24.19": [4 * k], "24.20": [k * k, k ** 3]}[stage]
        q_numbers = {int(n.replace(",", "")) for n in re.findall(r"\d[\d,]*", p.question_template)}
        for v in values:
            if v not in {k, 2, 3}:
                assert v not in q_numbers, (p.question_template, v)
            assert f"{v:,}" in p.answer


def test_residue_pools_are_complete(draws):
    def squares(m):
        return {r * r % m for r in range(m)}

    moduli = {_data(p)["m"] for p in draws["25.17"]}
    assert moduli == {m for m in range(3, 21) if (m - 1) not in squares(m)}
    assert len(moduli) == 14
    pairs = {(_data(p)["m"], _data(p)["t"]) for p in draws["25.18"]}
    assert pairs == {(m, t) for m in range(2, 14) for t in range(m) if t not in squares(m)}
    assert len(pairs) == 43
    pairs = {(_data(p)["m"], _data(p)["t"]) for p in draws["25.20"]}
    assert pairs == {(m, t) for m in (8, 9) for t in range(m) if t not in squares(m)}


def test_other_ranges(draws):
    es = {_data(p)["e"] for p in draws["24.21"]}
    assert es == set(range(2, 41, 2))
    assert {_data(p)["v"] for p in draws["24.21"]} == {"n", "m", "x", "t", "k", "y"}
    cs = {_data(p)["c"] for p in draws["25.19"]}
    assert all(c % 2 == 1 and 1 <= c <= 399 for c in cs) and max(cs) >= 380
    cs = {_data(p)["c"] for p in draws["26.17"]}
    assert cs <= set(range(1, 201)) and max(cs) >= 190


@pytest.mark.parametrize("stage", sorted(STAGES))
def test_no_template_forbids_the_proof(stage, draws):
    """B-1: the tool channel proves the claim, so no question may say not to."""
    for p in draws[stage]:
        assert not re.search(r"without proving|do not prove|no proof|leave the proof", p.question_template)


def test_answers_use_sibling_notation(draws):
    for stage in STAGES:
        for p in draws[stage]:
            assert not re.search(r"==|!=|>=|<=|\*", p.answer), p.answer
            assert not re.search(r"(?<![\d,])\d{4,}", p.answer), p.answer  # thousands grouped


def _formatted(problem, seed):
    from olympiad_data.core.formatter import ProblemFormatter
    from olympiad_data.language import create_spinner

    return ProblemFormatter().format(create_spinner(seed=seed).spin_problem(problem)).text


@pytest.mark.parametrize("stage", sorted(STAGES))
def test_dsl_record_fits_512_under_both_tokenizers(stage, draws):
    transformers = pytest.importorskip("transformers")
    from olympiad_data.core.tokenizer import create_special_tokens_dict

    try:
        toks = []
        for name in ("bigcode/starcoder2-15b", "HuggingFaceTB/SmolLM2-135M"):
            tok = transformers.AutoTokenizer.from_pretrained(name)
            tok.add_special_tokens(create_special_tokens_dict())
            toks.append((name, tok))
    except Exception as exc:  # no cached tokenizer on this machine
        pytest.skip(f"tokenizer unavailable: {exc}")
    for seed, p in zip(SEEDS, draws[stage]):
        text = _formatted(p, seed)
        for name, tok in toks:
            n = len(tok(text, add_special_tokens=False)["input_ids"]) + 1
            assert n <= 512, (stage, seed, name, n)
