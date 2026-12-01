"""Gates for the HD-B half-drop siblings 24.22, 24.23, 24.24, 26.19, 26.20.

Each sibling replaces a proof-machinery ``core`` tool lane whose admission
predicate dropped more than half of the old stage's draws (maintainer ruling
2026-09-27, lint L66 / REVIEW-2 M-14). The tests fail when a generator brings
back the cause of the old bad draws: a template that forbids the proof (24.2),
a template that does not fix the witness (24.8), a template that does not define
the normal form (24.15), a template that does not state the sum or prints the
closed form (26.2), a template that leaves lpd undefined (26.5); and when an
answer is wrong, printed in the question, or not a function of the question.
The parents 24.1, 24.3 and 26.3 point at 24.17, 24.18 and 26.17
(core-wide-siblings.md); the last test checks that every parent lane is
`beside` and names its sibling.
"""
from __future__ import annotations

import dataclasses
import math
import random
import re
from collections import Counter, defaultdict
from fractions import Fraction
from pathlib import Path

import pytest

import olympiad_data.generators  # noqa: F401  registers every generator
from olympiad_data.certification.certifier import build_certification_report
from olympiad_data.generators.beside_siblings import halfdrop_24_26 as H
from olympiad_data.generators.cert_payload import decode_cert_payload
from olympiad_data.generators.registry import GeneratorRegistry
from olympiad_data.traces.strategy import verify_strategy_trace

SEEDS = range(1, 401)
MINUS = "−"
STAGES = {
    # stage: (parent, registry name, minimum distinct instances over seeds 1-400, maximum modal answer share)
    "24.22": ("24.2", "square_nonneg_bound_24_22", 350, 0.05),
    "24.23": ("24.8", "exists_witness_value_24_23", 250, 0.05),
    "24.24": ("24.15", "linear_normal_form_24_24", 350, 0.05),
    "26.19": ("26.2", "arith_sum_closed_form_26_19", 300, 0.05),
    "26.20": ("26.5", "lpd_move_count_26_20", 200, 0.35),
}
TRACES = Path(__file__).resolve().parents[2] / "docs/specs/02-track-b-curriculum-and-rl/traces/band-24-27-proof-machinery"
_NUM = re.compile(r"(?<![\w.])\d{1,3}(?:,\d{3})+(?!\d)|(?<![\w.,])\d+(?!\d)")


def _nums(text: str) -> set[int]:
    return {int(m.group(0).replace(",", "")) for m in _NUM.finditer(text)}


def _int(text: str) -> int:
    return int(text.replace(",", "").replace(MINUS, "-"))


def _data(p):
    return decode_cert_payload(p.cert_payload)


@pytest.fixture(scope="module")
def draws():
    out = {}
    for stage, (_, registry, _, _) in STAGES.items():
        gen = GeneratorRegistry.get(registry)
        out[stage] = [gen.generate(difficulty=1.0, _rng=random.Random(seed)) for seed in SEEDS]
    return out


@pytest.mark.parametrize("stage", sorted(STAGES))
def test_registered_with_parent(stage):
    parent, registry, _, _ = STAGES[stage]
    assert GeneratorRegistry.for_stage(stage, instantiate=False) == [registry]
    gen = GeneratorRegistry.get(registry)
    assert gen.beside_of == parent
    p = gen.generate(difficulty=1.0, _rng=random.Random(1))
    assert _data(p)["beside_of"] == parent and p.stage == stage


@pytest.mark.parametrize("stage", sorted(STAGES))
def test_every_draw_certifies_at_c2_and_trace_validates(stage, draws):
    for p in draws[stage]:
        report = verify_strategy_trace(tuple(s.content for s in p.steps))
        assert report.valid, report.errors
        cert = build_certification_report(p, policy="olympiad_certified")
        assert cert.accepted, [(c.id, c.status.name, c.message) for c in cert.checks]
        assert cert.achieved_level.name == "C2_PROOF_LEAF", (p.question_template, cert.achieved_level)


@pytest.mark.parametrize("stage", sorted(STAGES))
def test_oracle_refutes_a_perturbed_answer(stage, draws):
    for p in draws[stage][:20]:
        wrong = re.sub(r"\d+", lambda m: str(int(m.group(0)) + 1), p.answer, count=1)
        assert wrong != p.answer
        report = build_certification_report(dataclasses.replace(p, answer=wrong, symbolic_answer=wrong),
                                            policy="olympiad_certified")
        assert not report.accepted
        assert any(c.id.startswith("beside_hd_") and c.status.name == "REFUTED" for c in report.checks)


@pytest.mark.parametrize("stage", sorted(STAGES))
def test_question_determines_answer_and_trace(stage, draws):
    answers, traces = defaultdict(set), defaultdict(set)
    for p in draws[stage]:
        answers[p.question_template].add(p.answer)
        traces[p.question_template].add(tuple(s.content for s in p.steps))
    assert all(len(v) == 1 for v in answers.values())
    assert all(len(v) == 1 for v in traces.values())


@pytest.mark.parametrize("stage", sorted(STAGES))
def test_instance_space_every_template_and_modal_share(stage, draws):
    _, registry, minimum, modal_max = STAGES[stage]
    instances = {repr(_data(p)["instance"]) for p in draws[stage]}
    assert len(instances) >= minimum, len(instances)
    modal = Counter(p.answer for p in draws[stage]).most_common(1)[0][1] / len(draws[stage])
    assert modal <= modal_max, modal
    n_templates = len(GeneratorRegistry.get(registry).QUESTIONS)
    assert {_data(p)["template"] for p in draws[stage]} == set(range(n_templates))


@pytest.mark.parametrize("stage", sorted(STAGES))
def test_no_template_forbids_the_proof(stage, draws):
    """The parents' excluded templates said "do not prove", "without proving",
    "leave the proof for later"; the tool channel proves, so no sibling may."""
    for p in draws[stage]:
        assert not re.search(r"[Dd]o not prove|without prov|no proof|proof for later|[Bb]efore proving|not the proof",
                             p.question_template), p.question_template


def test_24_22_premise_named_and_sides_computed(draws):
    for p in draws["24.22"]:
        d = _data(p)
        a, b = d["a"], d["b"]
        q = p.question_template
        assert "(a − b)^2" in q and "≥ 0" in q and f"a = {a}" in q and f"b = {b}" in q, q
        lhs, rhs = (_int(x) for x in p.answer.split(" ≥ "))
        assert (lhs, rhs) == (a * a + b * b, 2 * a * b)
        assert lhs - rhs == (a - b) ** 2
        assert not {lhs, rhs} & _nums(q), q


def test_24_23_witness_stated_varied_and_value_not_printed(draws):
    off_k = 0
    for p in draws["24.23"]:
        d = _data(p)
        k, w = d["k"], d["w"]
        q = p.question_template
        assert f"n^2 + n + {k}" in q and (f"n = {w}" in q or f"f({w})" in q), q
        assert w % k == 0 or (w + 1) % k == 0
        value = _int(p.answer)
        assert value == w * w + w + k and value % k == 0 and value // k >= 2
        assert value not in _nums(q), q
        off_k += w != k
    assert off_k >= len(draws["24.23"]) // 2  # the witness is not always n = k (the parent's kept template)


def test_24_24_normal_form_defined_and_root_matches(draws):
    for p in draws["24.24"]:
        d = _data(p)
        a, b, c, dd = d["a"], d["b"], d["c"], d["d"]
        q = p.question_template
        assert "kx = m" in q, q
        assert ("k > 0" in q or "positive" in q) and ("gcd" in q or "common factor" in q), q
        assert 2 <= abs(a) <= H.COEF_MAX and 2 <= abs(c) <= H.COEF_MAX and a != c and b and dd
        span = re.search(r"\$([^$]*)\$", q).group(1)
        ops = re.findall(r"(?<=x )[+−](?= \d)|=", span)
        assert len(ops) == 3 and ops[1] == "=", span  # one signature template: x-term, op, constant on each side
        m_ = re.fullmatch(r"(\d*)x = (−?\d+)", p.answer)
        assert m_, p.answer
        k = int(m_.group(1) or 1)
        m = _int(m_.group(2))
        assert k > 0 and math.gcd(k, m) == 1
        assert Fraction(m, k) == Fraction(dd - b, a - c)


def test_26_19_sum_stated_closed_form_right_and_not_printed(draws):
    for p in draws["26.19"]:
        d = _data(p)
        a, dd = d["a"], d["d"]
        q = p.question_template
        assert f"{a} + {dd}i" in q or f"first term {a} and common difference {dd}" in q, q
        m_ = re.fullmatch(r"S\(n\) = (\d+)n\^2 ([+−]) (\d+)n", p.answer)
        assert m_, p.answer
        e, f = int(m_.group(1)), int(m_.group(3)) * (1 if m_.group(2) == "+" else -1)
        for n in range(1, 11):
            assert sum(a + dd * i for i in range(n)) == e * n * n + f * n
        assert p.answer not in q and "n^2" not in q


def test_26_20_lpd_defined_and_count_right(draws):
    for p in draws["26.20"]:
        n0 = _data(p)["n0"]
        q = p.question_template
        assert re.search(r"largest (proper )?divisor", q) and str(n0) in q, q
        n, moves = n0, 0
        while n > 1:
            n -= max(dv for dv in range(1, n) if n % dv == 0)
            moves += 1
        assert p.answer == str(moves)


def test_lane_blocks_drop_nothing():
    """The sibling lanes carry no admission predicate: every draw is good data."""
    text = (TRACES / "halfdrop-siblings-hd-b.md").read_text()
    blocks = re.findall(r"```lane\n(.*?)```", text, flags=re.S)
    stages = {re.search(r"^stage: (\S+)", b, flags=re.M).group(1) for b in blocks}
    assert stages == set(STAGES)
    for b in blocks:
        assert not re.search(r"^(exclude|degenerate):", b, flags=re.M), b


PARENTS = {"24.1": "24.17", "24.2": "24.22", "24.3": "24.18", "24.8": "24.23",
           "24.15": "24.24", "26.2": "26.19", "26.3": "26.17", "26.5": "26.20"}


def test_parent_lanes_are_beside_and_name_their_sibling():
    """The old half-drop lanes emit no tool record (maintainer 2026-09-27): each
    coverage row is `beside` and names the sibling stage."""
    text = (TRACES / "proof-machinery.md").read_text()
    for parent, sibling in PARENTS.items():
        row = re.search(rf"^{re.escape(parent)} \| core \| lean \| (\w+) \| (.*)$", text, flags=re.M)
        assert row, parent
        assert row.group(1) == "beside", (parent, row.group(1))
        assert re.search(rf"\b{re.escape(sibling)}\b", row.group(2)), (parent, row.group(2))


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


def test_26_20_longest_run_fits_512():
    """The longest run of the whole start range (n0 = 283, 13 moves), not only
    the seeds 1-400 draws, stays under the d512 ceiling."""
    transformers = pytest.importorskip("transformers")
    from olympiad_data.core.tokenizer import create_special_tokens_dict

    worst = max(range(H.N_MIN, H.N_MAX + 1), key=lambda n: len(H.lpd_run(n)))
    gen = GeneratorRegistry.get("lpd_move_count_26_20")
    found = []
    for seed in range(1, 20000):
        p = gen.generate(difficulty=1.0, _rng=random.Random(seed))
        if _data(p)["n0"] == worst:
            found.append((seed, p))
        if len({_data(x)["template"] for _, x in found}) == len(gen.QUESTIONS):
            break
    assert found, worst
    try:
        tok = transformers.AutoTokenizer.from_pretrained("bigcode/starcoder2-15b")
        tok.add_special_tokens(create_special_tokens_dict())
    except Exception as exc:
        pytest.skip(f"tokenizer unavailable: {exc}")
    for seed, p in found:
        n = len(tok(_formatted(p, seed), add_special_tokens=False)["input_ids"]) + 1
        assert n <= 512, (seed, n)
