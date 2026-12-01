"""Gates for the band-23 beside siblings 23.13, 23.14 and 23.15.

Requirements: band-16-23 family files §8 (theorem-families B-15..B-18,
recognition B-R4..B-R7) and DIVERSITY-1 H3. Each test fails when the
generator breaks the requirement its sibling exists for. Draws go through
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
    "23.13": ("23.3", "crt_graph_drawn_23_13"),
    "23.14": ("23.12", "two_step_compositions_23_14"),
    "23.15": ("23.2", "noncoprime_linear_congruence_23_15"),
}


def _draws(stage: str) -> list:
    gen = GeneratorRegistry.get(GeneratorRegistry.for_stage(stage, instantiate=False)[0])
    return [gen.generate(difficulty=1.0, _rng=random.Random(seed)) for seed in SEEDS]


@pytest.fixture(scope="module")
def draws():
    return {stage: _draws(stage) for stage in STAGES}


def _payload(p) -> dict:
    return decode_cert_payload(p.cert_payload)


@pytest.mark.parametrize("stage", sorted(STAGES))
def test_registered_with_parent(stage):
    parent, registry = STAGES[stage]
    assert GeneratorRegistry.for_stage(stage, instantiate=False)[0] == registry
    gen = GeneratorRegistry.get(registry)
    assert gen.beside_of == parent
    problem = gen.generate(difficulty=1.0, _rng=random.Random(1))
    assert _payload(problem)["beside_of"] == parent and problem.stage == stage


@pytest.mark.parametrize("stage", sorted(STAGES))
def test_every_draw_certifies_at_c2_under_production_policy(stage, draws):
    for problem in draws[stage][:200]:
        assert verify_strategy_trace(tuple(s.content for s in problem.steps)).valid
        report = build_certification_report(problem, policy="olympiad_certified")
        refuted = [(c.id, c.message) for c in report.checks if c.status.name == "REFUTED"]
        assert report.accepted and not refuted, (problem.question_template, refuted, report.achieved_level)
        assert report.achieved_level.name == "C2_PROOF_LEAF"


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
        wrong = "no solution" if p.answer != "no solution" else "1 mod 2"
        report = build_certification_report(dataclasses.replace(p, answer=wrong, symbolic_answer=wrong),
                                            policy="olympiad_certified")
        assert not report.accepted
        assert any(c.id.startswith("beside_") and c.status.name == "REFUTED" for c in report.checks)


@pytest.mark.parametrize("stage", sorted(STAGES))
def test_modal_answer_share(stage, draws):
    counts = Counter(p.answer for p in draws[stage])
    assert max(counts.values()) / len(draws[stage]) <= 0.55, counts.most_common(3)


# ---------------------------------------------------------------- 23.13


def test_23_13_systems_are_drawn_and_written_as_congruences(draws):
    """B-16: no case tag, congruences as congruences; B-17: >= 50 systems per lane."""
    systems = defaultdict(set)
    for p in draws["23.13"]:
        q = p.question_template
        assert "case:" not in q and "((" not in q
        system = _payload(p)["system"]
        for a, m in system:
            assert f"x ≡ {a} (mod {m})" in q or f"$x\\equiv {a}\\pmod{{{m}}}$" in q
        systems[p.problem_type].add(repr(system))
    assert set(systems) == {"compatible_graph", "incompatible_graph", "duplicate_node", "shared_gcd_chain"}
    assert all(len(v) >= 50 for v in systems.values()), {k: len(v) for k, v in systems.items()}


def test_23_13_verdict_is_computed_not_worded(draws):
    """B-18: the lanes share one question bank; the verdict follows the data."""
    banks = defaultdict(set)
    for p in draws["23.13"]:
        skeleton = re.sub(r"\$?x(?:\\equiv| ≡) \d+ ?(?:\\pmod\{\d+\}|\(mod \d+\))\$?", "C", p.question_template)
        banks[p.problem_type].add(skeleton)
        system = _payload(p)["system"]
        lcm = math.lcm(*(m for _, m in system))
        sols = [x for x in range(lcm) if all(x % m == a for a, m in system)]
        assert (p.answer == "no solution") == (not sols)
        assert (p.answer == "no solution") == (p.problem_type == "incompatible_graph")
    assert len({frozenset(v) for v in banks.values()}) == 1


# ---------------------------------------------------------------- 23.14


def test_23_14_lanes_compose_two_steps(draws):
    lanes = Counter(p.problem_type for p in draws["23.14"])
    assert set(lanes) == {"crt_then_euler", "lte_then_order", "pell_then_residue", "square_multiplier"}
    instances = defaultdict(set)
    for p in draws["23.14"]:
        d = _payload(p)
        instances[p.problem_type].add(repr(d["instance"]))
        assert "lane" not in p.question_template and "then" not in p.question_template
        ops = [s.content for s in p.steps]
        if p.problem_type == "crt_then_euler":
            x = next(v for v in range(d["M"]) if v % d["m1"] == d["a1"] and v % d["m2"] == d["a2"])
            assert p.answer == f"{pow(x, d['e'], d['M']):,}"
            assert any(f"⇒ x={x}" in s for s in ops) and any(s.startswith("eval: φ(") for s in ops)
        elif p.problem_type == "lte_then_order":
            mod = 2 ** d["t"]
            assert int(p.answer) == next(e for e in range(1, mod + 1) if pow(d["b"], e, mod) == 1)
            assert any("v₂(" in s for s in ops)
        elif p.problem_type == "pell_then_residue":
            y = next(y for y in range(1, 100) if math.isqrt(d["D"] * y * y + 1) ** 2 == d["D"] * y * y + 1)
            x = math.isqrt(d["D"] * y * y + 1)
            assert p.answer == f"({x % d['m']}, {y % d['m']})"
        else:
            k = math.isqrt(d["n"])
            assert p.answer == (f"x = {k}y" if k * k == d["n"] else "no solution")
    assert all(len(v) >= 40 for v in instances.values()), \
        {k: len(v) for k, v in instances.items()}


def test_23_14_square_multiplier_draws_both_outcomes(draws):
    kinds = Counter(_payload(p)["branch"] for p in draws["23.14"] if p.problem_type == "square_multiplier")
    assert kinds["square_multiplier:square"] >= 15 and kinds["square_multiplier:prime"] >= 15
    assert kinds["square_multiplier:nonsquare"] >= 15


# ---------------------------------------------------------------- 23.15


def test_23_15_every_operand_stated_and_both_outcomes(draws):
    """B-15: one bank, every operand in the question, both outcomes drawn."""
    outcomes = Counter()
    for p in draws["23.15"]:
        d = _payload(p)
        q = p.question_template
        for v in (d["a"], d["b"], d["m"]):
            assert re.search(rf"(?<!\d){v}(?!\d)", q)
        assert math.gcd(d["a"], d["m"]) > 1
        sols = [x for x in range(d["m"]) if (d["a"] * x - d["b"]) % d["m"] == 0]
        expected = "no solution" if not sols else "{" + ", ".join(str(s) for s in sols) + "}"
        assert p.answer == expected
        outcomes[not sols] += 1
    assert min(outcomes.values()) >= 150


# ---------------------------------------------------------------- 512 ceiling


@pytest.mark.parametrize("stage", sorted(STAGES))
def test_dsl_record_fits_512_under_both_tokenizers(stage):
    transformers = pytest.importorskip("transformers")
    from olympiad_data.core.formatter import ProblemFormatter
    from olympiad_data.core.tokenizer import create_special_tokens_dict
    from olympiad_data.language import create_spinner

    try:
        toks = []
        for name in ("bigcode/starcoder2-15b", "HuggingFaceTB/SmolLM2-135M"):
            tok = transformers.AutoTokenizer.from_pretrained(name)
            tok.add_special_tokens(create_special_tokens_dict())
            toks.append((name, tok))
    except Exception as exc:  # no cached tokenizer on this machine
        pytest.skip(f"tokenizer unavailable: {exc}")
    gen = GeneratorRegistry.get(GeneratorRegistry.for_stage(stage, instantiate=False)[0])
    formatter = ProblemFormatter()
    for seed in SEEDS:
        problem = gen.generate(difficulty=1.0, _rng=random.Random(seed))
        text = formatter.format(create_spinner(seed=seed).spin_problem(problem)).text
        for name, tok in toks:
            n = len(tok(text, add_special_tokens=False)["input_ids"]) + 1
            assert n <= 512, (stage, seed, name, n)
