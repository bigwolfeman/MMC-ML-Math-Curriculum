"""Gates for the band-8 beside siblings 8.8-8.11 (generators/beside_siblings/number_theory_08.py).

Each sibling exists for one requirement of the band-8 family file §8
(docs/specs/02-track-b-curriculum-and-rl/traces/band-08-number-theory/strategy.md):
8.8 B-1 (a non-constant boundary residue), 8.9 B-2 (a neutral solvability
question drawing both verdicts per equation kind), 8.10 B-5 (a neutral
candidate question), 8.11 B-9 (valid and invalid Euclid pairs from ranges).
A test here fails when the generator stops meeting its requirement.

Band 8 is a computational certification stage: the certifier checks the
trace shape and does not run domain oracles, so the independent recompute
(certification/oracles/beside_families_b8.py) is run here directly.
"""
from __future__ import annotations

import dataclasses
import random
import re
from collections import Counter, defaultdict

import pytest

import olympiad_data.generators  # noqa: F401  registers every generator
from olympiad_data.certification.certifier import build_certification_report
from olympiad_data.certification.oracles import beside_siblings as oracle
from olympiad_data.generators.cert_payload import decode_cert_payload
from olympiad_data.generators.registry import GeneratorRegistry
from olympiad_data.traces.computational import verify_computational_trace

SEEDS = range(1, 401)
STAGES = {
    "8.8": ("8.1", "boundary_residue_linear_8_8"),
    "8.9": ("8.2", "integer_solvability_8_9"),
    "8.10": ("8.5", "candidate_class_8_10"),
    "8.11": ("8.7", "euclid_param_check_8_11"),
}


def _draws(stage: str) -> list:
    gen = GeneratorRegistry.get(GeneratorRegistry.for_stage(stage, instantiate=False)[0])
    return [gen.generate(difficulty=1.0, _rng=random.Random(seed)) for seed in SEEDS]


@pytest.fixture(scope="module")
def draws():
    return {stage: _draws(stage) for stage in STAGES}


@pytest.mark.parametrize("stage", list(STAGES))
def test_registered_with_parent(stage):
    parent, registry = STAGES[stage]
    assert GeneratorRegistry.for_stage(stage, instantiate=False)[0] == registry
    gen = GeneratorRegistry.get(registry)
    assert gen.beside_of == parent
    problem = gen.generate(difficulty=1.0, _rng=random.Random(1))
    assert problem.stage == stage
    assert decode_cert_payload(problem.cert_payload)["beside_of"] == parent


@pytest.mark.parametrize("stage", list(STAGES))
def test_certifies_and_independent_recompute_agrees(stage, draws):
    for problem in draws[stage][:200]:
        report = verify_computational_trace(problem)
        assert report.valid, report.errors
        cert = build_certification_report(problem, policy="olympiad_certified")
        assert cert.accepted, [(c.id, c.status.name, c.message) for c in cert.checks]
        result = oracle.certify(problem, report)
        statuses = [c.status.name for c in result.checks]
        assert statuses == ["VERIFIED"], (problem.question_template, problem.answer, result.checks)


@pytest.mark.parametrize("stage", list(STAGES))
def test_recompute_refutes_a_wrong_answer(stage, draws):
    labels = {"solution exists": "no solution", "no solution": "solution exists", "yes": "no", "no": "yes",
              "primitive triple": "not primitive", "not primitive": "primitive triple"}
    for problem in draws[stage][:20]:
        wrong = labels.get(problem.answer) or str(int(problem.answer.replace(",", "")) + 1)
        bad = dataclasses.replace(problem, answer=wrong, symbolic_answer=wrong)
        result = oracle.certify(bad, verify_computational_trace(bad))
        assert [c.status.name for c in result.checks] == ["REFUTED"]


@pytest.mark.parametrize("stage", list(STAGES))
def test_question_determines_answer_and_trace(stage, draws):
    answers, traces = defaultdict(set), defaultdict(set)
    for p in draws[stage]:
        answers[p.question_template].add(p.answer)
        traces[p.question_template].add(tuple(s.content for s in p.steps))
    assert all(len(v) == 1 for v in answers.values())
    assert all(len(v) == 1 for v in traces.values())


@pytest.mark.parametrize("stage,minimum", [("8.8", 250), ("8.9", 330), ("8.10", 330), ("8.11", 300)])
def test_instance_space(stage, minimum, draws):
    assert len({repr(decode_cert_payload(p.cert_payload)["instance"]) for p in draws[stage]}) >= minimum


# ------------------------------------------------------------------ 8.8 (B-1)


def test_8_8_answer_varies_and_is_not_a_copy(draws):
    problems = draws["8.8"]
    answers = Counter(p.answer for p in problems)
    assert len(answers) >= 60
    assert answers["0"] / len(problems) <= 0.25  # k = 1 (the old constant answer) is a minority
    for p in problems:
        d = decode_cert_payload(p.cert_payload)
        m, k, r = d["m"], d["k"], d["r"]
        assert r == m - 1
        assert int(p.answer.replace(",", "")) == (1 - k) % m
        numbers = {int(x.replace(",", "")) for x in re.findall(r"\d[\d,]*", p.question_template)}
        if p.answer != "0":
            assert int(p.answer.replace(",", "")) not in numbers, p.question_template


# ------------------------------------------------------------------ 8.9 (B-2)


def test_8_9_each_lane_draws_both_verdicts_under_one_neutral_wording(draws):
    per_lane = defaultdict(Counter)
    for p in draws["8.9"]:
        per_lane[p.problem_type][p.answer] += 1
        q = p.question_template
        assert re.fullmatch(r"(Decide whether .* has an integer solution\.|Does .* have an integer solution\?|"
                            r"Is there an integer solution of .*\?)", q), q
        assert not re.search(r"Show|Reject|obstruction|incompatible|gcd", q)
    assert set(per_lane) == {"sum_two_squares", "square_congruence", "linear_congruence", "crt_pair"}
    for lane, counts in per_lane.items():
        assert set(counts) == {"solution exists", "no solution"}, lane
        assert max(counts.values()) / sum(counts.values()) <= 0.65, (lane, counts)


def test_8_9_sum_two_squares_is_not_decided_by_n_mod_4(draws):
    """No-instances beyond N ≡ 3 (mod 4): the mod-4 rule alone must not decide the lane."""
    hard_no = [p for p in draws["8.9"] if p.problem_type == "sum_two_squares" and p.answer == "no solution"
               and decode_cert_payload(p.cert_payload)["n"] % 4 != 3]
    assert len(hard_no) >= 5


# ------------------------------------------------------------------ 8.10 (B-5)


def test_8_10_neutral_wording_and_balanced(draws):
    counts = Counter(p.answer for p in draws["8.10"])
    assert set(counts) == {"yes", "no"}
    assert max(counts.values()) / 400 <= 0.6
    for p in draws["8.10"]:
        assert not re.search(r"Verify|Confirm|passes|fails|Reject|not allowed|Show", p.question_template)
        assert "(n-0)" not in p.question_template


# ------------------------------------------------------------------ 8.11 (B-9)


def test_8_11_draws_valid_and_both_invalid_kinds(draws):
    kinds = Counter(decode_cert_payload(p.cert_payload)["branch"] for p in draws["8.11"])
    assert kinds["valid"] >= 150 and kinds["non_coprime"] >= 60 and kinds["same_parity"] >= 60, kinds
    for p in draws["8.11"]:
        assert not re.search(r"non-coprime|same-parity|coprimality|parity condition", p.question_template)
    old_bad_pairs = {(6, 3), (10, 4), (14, 8), (25, 10), (5, 3), (7, 5), (9, 1), (25, 23)}
    pairs = {tuple(decode_cert_payload(p.cert_payload)["instance"]) for p in draws["8.11"]}
    assert len(pairs - old_bad_pairs) >= 250


# ------------------------------------------------------------------ 512 ceiling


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
        problem = gen.generate(difficulty=1.0, _rng=random.Random(seed))
        text = formatter.format(create_spinner(seed=seed).spin_problem(problem)).text
        for name, tok in counters:
            n = len(tok(text, add_special_tokens=False)["input_ids"]) + 1
            assert n <= 512, (stage, seed, name, n)
