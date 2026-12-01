"""Gates for the band-16 beside siblings 16.19-16.24 (SIB-BESIDE-N16).

Each test fails when a generator breaks the requirement its sibling exists
for (band-16-23 trace-family files §8: B-A2, B-A3, B-A4, B-A6, B-3, B-9, B-12,
B-13, B-14, B-E1, B-E4, B-E7). Draws go through
``generate(difficulty=1.0, _rng=Random(seed))``, the training path's call.
"""
from __future__ import annotations

import dataclasses
import math
import random
from collections import Counter, defaultdict

import pytest

import olympiad_data.generators  # noqa: F401  registers every generator
from olympiad_data.certification.certifier import build_certification_report
from olympiad_data.generators.cert_payload import decode_cert_payload
from olympiad_data.generators.registry import GeneratorRegistry
from olympiad_data.traces.strategy import verify_strategy_trace

SEEDS = range(1, 401)
STAGES = {
    "16.19": ("16.17", "padic_valuation_siblings_16_19"),
    "16.20": ("16.13", "square_target_16_20"),
    "16.21": ("16.14", "pell_first_solution_16_21"),
    "16.22": ("16.11", "factorial_mod_n_16_22"),
    "16.23": ("16.9", "congruence_pair_16_23"),
    "16.24": ("16.15", "two_square_pairs_16_24"),
}


@pytest.fixture(scope="module")
def draws():
    out = {}
    for stage, (_, registry) in STAGES.items():
        gen = GeneratorRegistry.get(registry)
        out[stage] = [gen.generate(difficulty=1.0, _rng=random.Random(seed)) for seed in SEEDS]
    return out


def _pay(p):
    return decode_cert_payload(p.cert_payload)


# ---------------------------------------------------------------- shared


@pytest.mark.parametrize("stage", sorted(STAGES))
def test_registered_with_parent(stage):
    parent, registry = STAGES[stage]
    assert GeneratorRegistry.for_stage(stage, instantiate=False)[0] == registry
    gen = GeneratorRegistry.get(registry)
    assert gen.beside_of == parent
    p = gen.generate(difficulty=1.0, _rng=random.Random(1))
    assert _pay(p)["beside_of"] == parent and p.stage == stage


@pytest.mark.parametrize("stage", sorted(STAGES))
def test_certifies_c2_under_production_policy(stage, draws):
    for p in draws[stage][:150]:
        assert verify_strategy_trace(tuple(s.content for s in p.steps)).valid
        rep = build_certification_report(p, policy="olympiad_certified")
        assert rep.accepted, (p.question_template, [(c.id, c.status.name, c.message) for c in rep.checks])
        assert rep.achieved_level.name == "C2_PROOF_LEAF"
        assert not any(c.status.name == "REFUTED" for c in rep.checks)
        assert any(c.id.startswith("beside_") and c.status.name == "VERIFIED" for c in rep.checks)


@pytest.mark.parametrize("stage", sorted(STAGES))
def test_question_determines_answer_and_trace(stage, draws):
    answers, traces = defaultdict(set), defaultdict(set)
    for p in draws[stage]:
        answers[p.question_template].add(p.answer)
        traces[p.question_template].add(tuple(s.content for s in p.steps))
    assert all(len(v) == 1 for v in answers.values())
    assert all(len(v) == 1 for v in traces.values())


@pytest.mark.parametrize("stage", sorted(STAGES))
def test_oracle_refutes_a_wrong_answer(stage, draws):
    for p in draws[stage][:40]:
        wrong = {"no solution": "{(0, 1)}", "LTE applies": "LTE invalid", "LTE invalid": "LTE applies",
                 "solution exists": "no solution", "undefined": "0"}.get(p.answer)
        if wrong is None:
            wrong = "no solution" if not p.answer.isdigit() else str(int(p.answer) + 1)
        bad = dataclasses.replace(p, answer=wrong, symbolic_answer=wrong)
        rep = build_certification_report(bad, policy="olympiad_certified")
        assert not rep.accepted
        assert any(c.id.startswith("beside_") and c.status.name == "REFUTED" for c in rep.checks)


@pytest.mark.parametrize("stage,minimum", [
    ("16.19", 300), ("16.20", 200), ("16.21", 150), ("16.22", 150), ("16.23", 350), ("16.24", 200),
])
def test_instance_space(stage, minimum, draws):
    assert len({repr(_pay(p)["instance"]) for p in draws[stage]}) >= minimum


@pytest.mark.parametrize("stage", sorted(STAGES))
def test_no_answer_takes_more_than_60_percent(stage, draws):
    counts = Counter(p.answer for p in draws[stage])
    assert max(counts.values()) / len(draws[stage]) <= 0.60, counts.most_common(3)


# ---------------------------------------------------------------- per stage


def test_16_19_every_exponent_parity_and_both_lte_labels(draws):
    by_lane = defaultdict(list)
    for p in draws["16.19"]:
        by_lane[p.problem_type].append(p)
    v2 = by_lane["v2_power_difference"]
    parities = Counter(_pay(p)["e"] % 2 for p in v2)
    assert parities[0] >= 40 and parities[1] >= 40  # B-A3: odd exponents get a value
    for p in v2:
        d = _pay(p)
        n, k = d["b"] ** d["e"] - 1, 0
        while n % 2 == 0:
            n, k = n // 2, k + 1
        assert p.answer == str(k)
        assert f"v_2({d['b']}^{d['e']}-1)" in p.question_template  # B-A4
    lte = Counter(p.answer for p in by_lane["lte_branch"])
    assert set(lte) == {"LTE applies", "LTE invalid"} and min(lte.values()) >= 40  # B-A2, ruling P3
    vals = by_lane["valuation_or_undefined"]
    assert {p.answer == "undefined" for p in vals} == {True, False}  # B-A6
    for p in vals:
        assert (p.answer == "undefined") == (_pay(p)["v"] == 0)
        assert "Handle the zero" not in p.question_template


def test_16_20_targets_from_squares_nonsquares_and_zero(draws):
    kinds = Counter()
    for p in draws["16.20"]:
        d = _pay(p)
        exists = any(x * x % d["m"] == d["c"] for x in range(d["m"]))
        assert p.answer == ("solution exists" if exists else "no solution")
        kinds["zero" if d["c"] == 0 else "square" if exists else "non"] += 1
        assert "Reject" not in p.question_template and "nonresidue" not in p.question_template
    assert kinds["zero"] >= 15 and kinds["square"] >= 100 and kinds["non"] >= 150


def test_16_21_square_d_in_the_shared_wording(draws):
    square, solved = 0, 0
    for p in draws["16.21"]:
        d = _pay(p)["d"]
        if math.isqrt(d) ** 2 == d:
            square += 1
            assert p.answer == "no solution"
        else:
            solved += 1
            x, y = _pay(p)["x"], _pay(p)["y"]
            assert x * x - d * y * y == 1
            assert all(math.isqrt(d * z * z + 1) ** 2 != d * z * z + 1 for z in range(1, y))
        assert p.question_template.startswith(("Find", "Compute")) and "no solution" in p.question_template
    assert square >= 100 and solved >= 200


def test_16_22_names_the_quantity_and_mixes_prime_and_composite(draws):
    prime = 0
    for p in draws["16.22"]:
        n = _pay(p)["n"]
        assert int(p.answer) == math.factorial(n - 1) % n
        assert f"{n}" in p.question_template and "-1)!" in p.question_template  # B-9
        prime += all(n % q for q in range(2, math.isqrt(n) + 1))
    assert 150 <= prime <= 250


def test_16_23_same_modulus_pairs_share_the_wording(draws):
    same, templates = 0, defaultdict(set)
    for p in draws["16.23"]:
        d = _pay(p)
        sols = [x for x in range(d["m1"] * d["m2"]) if x % d["m1"] == d["a"] and x % d["m2"] == d["b"]]
        if d["m1"] == d["m2"]:
            same += 1
        templates[p.question_template.split(" x ≡")[0]].add(p.answer == "no solution")
        if not sols:
            assert p.answer == "no solution"
        else:
            r, m = (int(v.replace(",", "")) for v in p.answer.split(" mod "))
            assert r == sols[0] and m == d["m1"] * d["m2"] // math.gcd(d["m1"], d["m2"])
            assert r not in (d["a"], d["b"])  # B-4: no partial copy
    assert same >= 30
    assert all(v == {True, False} for v in templates.values())  # B-1, B-2: wording carries no verdict


def test_16_24_every_pair_listed(draws):
    for p in draws["16.24"]:
        n = _pay(p)["n"]
        pairs = sorted((x, y) for y in range(math.isqrt(n) + 1) for x in range(y + 1) if x * x + y * y == n)
        expected = "{" + ", ".join(f"({x}, {y})" for x, y in pairs) + "}" if pairs else "no solution"
        assert p.answer == expected
    assert any("), (" in p.answer for p in draws["16.24"])  # B-E1: a two-pair n occurs


# ---------------------------------------------------------------- 512 ceiling


@pytest.mark.parametrize("stage", sorted(STAGES))
def test_dsl_record_fits_512_under_both_tokenizers(stage):
    transformers = pytest.importorskip("transformers")
    from olympiad_data.core.formatter import ProblemFormatter
    from olympiad_data.core.tokenizer import create_special_tokens_dict
    from olympiad_data.language import create_spinner

    toks = []
    try:
        for name in ("bigcode/starcoder2-15b", "HuggingFaceTB/SmolLM2-135M"):
            tok = transformers.AutoTokenizer.from_pretrained(name)
            tok.add_special_tokens(create_special_tokens_dict())
            toks.append((name, tok))
    except Exception as exc:  # no cached tokenizer on this machine
        pytest.skip(f"tokenizer unavailable: {exc}")
    gen = GeneratorRegistry.get(STAGES[stage][1])
    fmt = ProblemFormatter()
    for seed in SEEDS:
        text = fmt.format(create_spinner(seed=seed).spin_problem(gen.generate(difficulty=1.0, _rng=random.Random(seed)))).text
        for name, tok in toks:
            n = len(tok(text, add_special_tokens=False)["input_ids"]) + 1
            assert n <= 512, (stage, seed, name, n)
