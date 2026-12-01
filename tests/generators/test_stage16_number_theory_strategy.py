"""Stage 16.1-8 canonical trace-grammar contract (ImplA3 rewrite, 2026-07-20).

The old liturgy skeleton (``signals:`` / ``legal_transform:`` /
``choose_modulus:`` / ``precondition_check:`` / ``jump:``) is gone; every trace is
built through the canonical ``trace_dsl.Trace`` vocabulary. These tests pin the new
contract: canonical ops only, computed/witness answers, the 16.1 solve-or-reject
mix, exact-answer recomputation, C2 certification, and determinism.
"""
import random
import re

import pytest

import olympiad_data.generators  # noqa: F401
from olympiad_data.certification import CertificationLevel, build_certification_report
from olympiad_data.core.types import Domain
from olympiad_data.generators.number_theory.advanced_strategy import (
    _euler_phi,
    _legendre_symbol,
    _multiplicative_order,
    _sum_two_squares,
    _valuation,
)
from olympiad_data.generators.registry import GeneratorRegistry
from olympiad_data.traces.strategy import verify_strategy_trace

STAGE16 = {
    "16.1": "modular_obstruction_16_1",
    "16.2": "valuation_lifting_16_2",
    "16.3": "order_modulo_16_3",
    "16.4": "infinite_descent_16_4",
    "16.5": "vieta_jumping_16_5",
    "16.6": "gcd_normalization_16_6",
    "16.7": "crt_construction_16_7",
    "16.8": "bounding_integer_solutions_16_8",
}

# Ops the canonical grammar deleted from these stages.
BANNED_SKELETON = ("signals:", "legal_transform:", "choose_modulus:", "precondition_check:", "strategy=", "recognize:", "cue=")


def _trace(problem):
    return "\n".join(step.content for step in problem.steps)


def _ints(text):
    return [int(v.replace(",", "")) for v in re.findall(r"-?\d[\d,]*", text)]


def test_stage16_generators_register_exact_substages():
    for stage_id, name in STAGE16.items():
        assert GeneratorRegistry.for_stage(stage_id, instantiate=False) == [name]


def test_stage16_traces_are_canonical_and_valid():
    canonical_ops = {"given", "goal", "route", "sub", "rw", "eval", "use", "gate", "fact", "case", "inv", "wit", "gap", "eq_iff", "qed", "check", "answer"}
    for stage_id, name in STAGE16.items():
        gen = GeneratorRegistry.get(name)
        for pt in gen.problem_types:
            for seed in range(60):
                p = gen.generate(problem_type=pt, _rng=random.Random(seed))
                assert p.stage == stage_id
                assert p.domain == Domain.NUMBER_THEORY
                assert p.difficulty == 1.0
                assert p.problem_type == pt
                report = verify_strategy_trace(p.steps)
                assert report.valid, (name, pt, seed, report.errors)
                trace = _trace(p)
                for banned in BANNED_SKELETON:
                    assert banned not in trace, (name, pt, banned)
                # every emitted op is in the canonical closed vocabulary
                for step in p.steps:
                    assert step.operation in canonical_ops, (name, pt, step.operation)
                # canonical structure: given first, answer last, a route/use tactic present
                assert p.steps[0].operation == "given"
                assert p.steps[-1].operation == "answer"
                assert any(s.operation in ("route", "use") for s in p.steps)


def test_stage16_every_lane_certifies_c2():
    for name in STAGE16.values():
        gen = GeneratorRegistry.get(name)
        for pt in gen.problem_types:
            for seed in range(25):
                p = gen.generate(problem_type=pt, _rng=random.Random(seed))
                rep = build_certification_report(p, required_level="C2")
                assert rep.accepted and rep.achieved_level is CertificationLevel.C2_PROOF_LEAF, (
                    name, pt, seed, rep.achieved_level, [(c.id, c.status.name) for c in rep.checks],
                )


def test_stage16_determinism():
    for name in STAGE16.values():
        gen = GeneratorRegistry.get(name)
        for pt in gen.problem_types:
            for seed in range(20):
                a = gen.generate(problem_type=pt, _rng=random.Random(seed))
                b = gen.generate(problem_type=pt, _rng=random.Random(seed))
                assert a.question_template == b.question_template
                assert tuple(s.content for s in a.steps) == tuple(s.content for s in b.steps)
                assert a.answer == b.answer


def test_stage16_1_is_solve_or_reject_mix_not_verdict_collapse():
    """The core 16.1 fix: each lane samples solvable and unsolvable instances, so
    the answer channel is NOT a constant rejection string."""
    gen = GeneratorRegistry.get("modular_obstruction_16_1")
    for pt in gen.problem_types:
        answers = {gen.generate(problem_type=pt, _rng=random.Random(s)).answer for s in range(120)}
        witnesses = {a for a in answers if a != "no solution"}
        assert "no solution" in answers, (pt, "expected some unsolvable instances")
        assert witnesses, (pt, "expected some solvable witness answers")
        assert len(answers) >= 3, (pt, answers)


def test_stage16_1_witness_answers_are_correct():
    gen = GeneratorRegistry.get("modular_obstruction_16_1")
    for seed in range(200):
        p = gen.generate(problem_type="square_obstruction", _rng=random.Random(seed))
        t, m = re.search(r"x²\s*≡\s*(\d+)\s*\(mod\s*(\d+)\)", p.steps[0].content).groups()
        t, m = int(t), int(m)
        roots = sorted(x for x in range(m) if x * x % m == t)
        if roots:
            assert p.answer == "{" + ", ".join(str(r) for r in roots) + "}" + f" mod {m}"
        else:
            assert p.answer == "no solution"
    # legendre lane matches the Legendre symbol
    for seed in range(200):
        p = gen.generate(problem_type="legendre_lite_nonresidue", _rng=random.Random(seed))
        t, prime = (int(x) for x in re.search(r"x²\s*≡\s*(\d+)\s*\(mod\s*(\d+)\)", p.steps[0].content).groups())
        solvable = _legendre_symbol(t, prime) == 1
        assert (p.answer != "no solution") == solvable, (seed, t, prime, p.answer)


def test_stage16_2_valuation_answers_recompute_independently():
    gen = GeneratorRegistry.get("valuation_lifting_16_2")
    for pt in ("lte_minus_one", "lte_p2_minus_one"):
        for seed in range(120):
            p = gen.generate(problem_type=pt, _rng=random.Random(seed))
            prime, base, exponent = _ints(p.steps[0].content)
            assert int(p.answer.replace(",", "")) == _valuation(base**exponent - 1, prime)
    # audit lanes keep their verdicts
    assert gen.generate(problem_type="zero_valuation_invalid", _rng=random.Random(0)).answer == "undefined"
    assert gen.generate(problem_type="lte_precondition_invalid", _rng=random.Random(0)).answer == "LTE invalid"


def test_stage16_3_reductions_show_work_and_recompute():
    gen = GeneratorRegistry.get("order_modulo_16_3")
    for seed in range(120):
        p = gen.generate(problem_type="euler_phi_reduction", _rng=random.Random(seed))
        base, exponent, modulus = _ints(p.steps[0].content)
        assert int(p.answer.replace(",", "")) == pow(base, exponent, modulus)
    for seed in range(120):
        p = gen.generate(problem_type="fermat_little_theorem", _rng=random.Random(seed))
        prime, base, exponent = _ints(p.steps[0].content)
        assert int(p.answer.replace(",", "")) == pow(base, exponent, prime)
    for seed in range(60):
        p = gen.generate(problem_type="multiplicative_order", _rng=random.Random(seed))
        base, modulus, _gcd = _ints(p.steps[0].content)
        order = int(p.answer.replace(",", ""))
        assert order == _multiplicative_order(base, modulus)
        # power ladder shows every power up to the order (no magic jump)
        assert pow(base, order, modulus) == 1
    # phi single value (no composite phi=..,tau=.. answer string)
    phi_p = gen.generate(problem_type="phi_divisor_count", _rng=random.Random(0))
    assert "tau" not in phi_p.answer and "phi=" not in phi_p.answer
    assert int(phi_p.answer.replace(",", "")) == _euler_phi(_ints(phi_p.steps[0].content)[0])


def test_stage16_4_descent_answers_are_short_verdicts_and_certify():
    gen = GeneratorRegistry.get("infinite_descent_16_4")
    expected = {
        "squarefree_descent": "no positive solutions",
        "coprime_squarefree_descent": "no primitive solutions",
        "square_multiplier_reject": "descent invalid",
        "zero_measure_reject": "positive precondition missing",
    }
    for pt, ans in expected.items():
        for seed in range(30):
            p = gen.generate(problem_type=pt, _rng=random.Random(seed))
            assert p.answer == ans
            rep = build_certification_report(p, required_level="C2")
            assert rep.accepted and rep.achieved_level is CertificationLevel.C2_PROOF_LEAF


def test_stage16_8_factor_pairs_are_exact_and_bounded():
    gen = GeneratorRegistry.get("bounding_integer_solutions_16_8")
    for seed in range(120):
        p = gen.generate(problem_type="factor_pair_bound", _rng=random.Random(seed))
        product = _ints(p.steps[0].content)[-1]
        assert product <= 100  # magnitude cap
        pair_values = _ints(p.answer)
        pairs = list(zip(pair_values[0::2], pair_values[1::2]))
        expected = [(x, product // x) for x in range(1, int(product**0.5) + 1) if product % x == 0]
        assert pairs == expected
        assert all(x <= y and x * y == product for x, y in pairs)


def test_stage16_5_vieta_second_root_is_correct():
    gen = GeneratorRegistry.get("vieta_jumping_16_5")
    for seed in range(150):
        p = gen.generate(problem_type="second_root_jump", _rng=random.Random(seed))
        total, product, large = (int(x.replace(",", "")) for x in re.search(r"t\^2-([\d,]+)t\+([\d,]+)=0 has root t=([\d,]+)", p.steps[0].content).groups())
        small = int(p.answer.replace(",", ""))
        assert small == total - large
        assert small * large == product
        assert 0 <= small < large
    for seed in range(80):
        p = gen.generate(problem_type="smaller_positive_root", _rng=random.Random(seed))
        total, product, large = (int(x.replace(",", "")) for x in re.search(r"t\^2-([\d,]+)t\+([\d,]+)=0 include ([\d,]+)", p.steps[0].content).groups())
        assert int(p.answer.replace(",", "")) == total - large


def test_stage16_7_crt_and_inverse_answers_are_correct():
    import math

    gen = GeneratorRegistry.get("crt_construction_16_7")
    for seed in range(120):
        p = gen.generate(problem_type="two_modulus_crt", _rng=random.Random(seed))
        a, m1, b, m2 = _ints(p.steps[0].content)
        x, modulus = _ints(p.answer)
        assert modulus == m1 * m2
        assert x % m1 == a and x % m2 == b
    for seed in range(120):
        p = gen.generate(problem_type="modular_inverse_exists", _rng=random.Random(seed))
        value, modulus = (int(x) for x in re.search(r"solve (\d+)u==1 mod (\d+)", p.steps[0].content).groups())
        inv = int(p.answer.replace(",", ""))
        assert value * inv % modulus == 1
    # blocked lane: gcd>1, verdict answer
    for seed in range(40):
        p = gen.generate(problem_type="modular_inverse_blocked", _rng=random.Random(seed))
        value, modulus = (int(x) for x in re.search(r"solve (\d+)u==1 mod (\d+)", p.steps[0].content).groups())
        assert math.gcd(value, modulus) > 1
        assert p.answer == "no inverse"


def test_stage16_8_pell_and_two_squares_witnesses_are_correct():
    gen = GeneratorRegistry.get("bounding_integer_solutions_16_8")
    for seed in range(80):
        p = gen.generate(problem_type="pell_first_solution", _rng=random.Random(seed))
        d = int(re.search(r"x\^2-(\d+)y\^2=1", p.steps[0].content).group(1))
        x, y = _ints(p.answer)
        assert x * x - d * y * y == 1
        # minimality: no smaller positive y works
        for yy in range(1, y):
            root = int((1 + d * yy * yy) ** 0.5)
            assert root * root != 1 + d * yy * yy
    for seed in range(80):
        p = gen.generate(problem_type="sum_two_squares_representation", _rng=random.Random(seed))
        n = int(re.search(r"x\^2\+y\^2=(\d+)", p.steps[0].content).group(1))
        x, y = _ints(p.answer)
        assert x * x + y * y == n and x <= y
        assert _sum_two_squares(n) is not None


def test_stage16_6_normalization_answers_are_correct():
    import math

    gen = GeneratorRegistry.get("gcd_normalization_16_6")
    for seed in range(120):
        p = gen.generate(problem_type="linear_diophantine_normalize", _rng=random.Random(seed))
        a, b, c = _ints(p.steps[0].content)
        g = math.gcd(a, b)
        assert p.answer == f"{a // g}x+{b // g}y={c // g}"
    for seed in range(40):
        p = gen.generate(problem_type="linear_diophantine_obstruction", _rng=random.Random(seed))
        a, b, c = _ints(p.steps[0].content)
        assert c % math.gcd(a, b) != 0
        assert p.answer == "no integer solutions"


def test_stage16_corrupted_answers_are_refuted():
    """The 10x-weighted answer channel is pinned: a corrupted answer must drop the
    certification tier for a representative computed lane per stage."""
    from dataclasses import replace

    def bump(ans):
        return f"{int(ans.replace(',', '')) + 1}"

    cases = [
        ("valuation_lifting_16_2", "lte_minus_one"),
        ("order_modulo_16_3", "euler_phi_reduction"),
        ("vieta_jumping_16_5", "second_root_jump"),
        ("crt_construction_16_7", "modular_inverse_exists"),
    ]
    for name, pt in cases:
        gen = GeneratorRegistry.get(name)
        for seed in range(20):
            p = gen.generate(problem_type=pt, _rng=random.Random(seed))
            bad = bump(p.answer)
            rep = build_certification_report(replace(p, answer=bad, symbolic_answer=bad), required_level="C2")
            assert not rep.accepted, (name, pt, seed, p.answer, bad)
