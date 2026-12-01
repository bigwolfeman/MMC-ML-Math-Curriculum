"""Repair-queue items D-73, D-74 and D-75 (maintainer go-ahead 2026-10-06).

D-75, 8.4 `PrimeValuationGenerator`: two templates glued the two factors
(`$26,411^19^1$` for 26,411^1 · 9^1), and no exponent had braces (`5^10` renders
as 5^1 followed by 0). Every template now writes `\\cdot` between the powers and
`^{...}` on every exponent. The test parses each question's product back and
recomputes the answer from it, so a glued product or a lost exponent digit fails.

D-73, 23.12 `crt_then_euler`: the question stated a fixed CRT pair and then asked
for a power of an unrelated base. The CRT residue is now the base of the power.

D-74, band 15: lanes whose instance space was a handful of values. The widened
ranges are pinned here, with the two budgets that bound them: the 512-token DSL
ceiling of the d512 seed, and the Lean kernel budget of the lanes whose statement
is decided by enumeration (those keep 60% of draws at or under the Lean cap, so the
Lean block's `exclude:` drops under half of a lane's draws, STYLE §6.4).
"""
from __future__ import annotations

import collections
import dataclasses
import math
import random
import re

import pytest

import olympiad_data.generators  # noqa: F401  registers every generator
from olympiad_data.certification import build_certification_report
from olympiad_data.generators.combinatorics import deep_strategy as DS
from olympiad_data.generators.combinatorics import strategy as CS
from olympiad_data.generators.number_theory.strategy import PrimeValuationGenerator
from olympiad_data.generators.registry import GeneratorRegistry

SEEDS = range(1, 401)

# ---------------------------------------------------------------- D-75 (8.4)

_NUM = r"(\d{1,3}(?:,\d{3})*)"
_PRODUCT = re.compile(rf"{_NUM}\^\{{(\d+)\}}\\cdot{_NUM}\^\{{(\d+)\}}")
_THRESHOLD_POWER = re.compile(rf"\$(\d)\^\{{(\d+)\}}(?:\$|\\mid)")
_PRIME = re.compile(r"(?:v_(\d)\(|the (\d)-adic)")
# One pattern per template, with the numbers masked: all six must be drawn.
_TEMPLATES_84 = (
    "Decide whether $#^{#}$ divides $#^{#}\\cdot#^{#}$.",
    "Use valuations to test $#^{#}\\mid #^{#}\\cdot#^{#}$.",
    "Compare the #-adic exponent of $#^{#}\\cdot#^{#}$ with #.",
    "Find $v_#(#^{#}\\cdot#^{#})$ for $p=#$.",
    "Compute the #-adic valuation of $#^{#}\\cdot#^{#}$.",
    "Add prime exponents to evaluate $v_#(#^{#}\\cdot#^{#})$.",
)


def _valuation(p: int, n: int) -> int:
    k = 0
    while n % p == 0:
        n //= p
        k += 1
    return k


def _mask(question: str) -> str:
    return re.sub(r"\d{1,3}(?:,\d{3})+|\d+", "#", question)


def test_d75_every_84_template_writes_the_product_and_braces_every_exponent():
    gen = PrimeValuationGenerator()
    seen = collections.Counter()
    for problem_type in gen.problem_types:
        for seed in SEEDS:
            p = gen.generate(problem_type=problem_type, _rng=random.Random(seed))
            q = p.question_template
            seen[_mask(q)] += 1
            # no exponent without braces: every `^` opens a brace
            assert re.search(r"\^(?!\{)", q) is None, q
            m = _PRODUCT.search(q)
            assert m is not None, f"no `A^{{r}}\\cdot B^{{s}}` product in {q!r}"
            n1, a, n2, b = (int(g.replace(",", "")) for g in m.groups())
            product = n1**a * n2**b
            if problem_type == "product_power_valuation":
                prime = int(next(g for g in _PRIME.search(q).groups() if g))
                assert int(p.answer.replace(",", "")) == _valuation(prime, product), q
            else:
                head = _THRESHOLD_POWER.search(q)
                if head is not None:
                    prime, target = int(head.group(1)), int(head.group(2))
                else:  # "Compare the p-adic exponent of N with t."
                    prime = int(re.search(r"the (\d)-adic", q).group(1))
                    target = int(re.search(r"with (\d+)\.$", q).group(1))
                want = "yes" if _valuation(prime, product) >= target else "no"
                assert p.answer == want, q
    assert set(seen) == set(_TEMPLATES_84), sorted(set(seen) ^ set(_TEMPLATES_84))


def test_d75_glued_product_is_what_the_old_template_rendered():
    """The parse-back above is a real check: the pre-D-75 surface of seed 6 does not parse."""
    assert _PRODUCT.search("Compute the 7-adic valuation of $26,411^19^1$.") is None
    assert _PRODUCT.search("Compute the 7-adic valuation of $26,411^{1}\\cdot9^{1}$.") is not None


# sha256 over (answer, step contents, step operations) of `product_power_valuation` at seeds 1-400. The trace lines
# do not quote the question, so D-75 left them byte-identical: the digest of all four problem types was
# 93a30779... at a72d90e (before D-75) and at 87173f3 (after it), and this one-lane digest was taken at 87173f3.
# D-76 (2026-10-06) drew the threshold lane again on purpose (tests/generators/test_repair_d76.py); it must
# leave this lane byte-identical too.
_PRODUCT_TRACE_DIGEST_87173F3 = "01fb21cb8b72d5f0f9f13a04c6472406c478cea717ebf50eb2dcfe510042883a"


def test_d75_dsl_trace_and_answer_are_unchanged_by_the_question_fix():
    import hashlib

    gen = PrimeValuationGenerator()
    h = hashlib.sha256()
    for problem_type in ("product_power_valuation",):
        for seed in SEEDS:
            p = gen.generate(problem_type=problem_type, _rng=random.Random(seed))
            h.update(repr((p.answer, [s.content for s in p.steps], [s.operation for s in p.steps])).encode())
    assert h.hexdigest() == _PRODUCT_TRACE_DIGEST_87173F3


# ---------------------------------------------------------------- D-73 (23.12)

_CRT_GIVEN = re.compile(r"the least x with x==(\d+) mod (\d+), x==(\d+) mod (\d+), compute x\^(\d+) mod (\d+)")


def _gen_23_12():
    return GeneratorRegistry.get("nt_multi_lemma_assembly_23_12")


def test_d73_the_crt_residue_is_the_base_of_the_power():
    instances = set()
    for seed in SEEDS:
        p = _gen_23_12().generate(problem_type="crt_then_euler", _rng=random.Random(seed))
        m = _CRT_GIVEN.search(p.question_template)
        assert m is not None, p.question_template
        a1, m1, a2, m2, e, mod = (int(g) for g in m.groups())
        assert math.gcd(m1, m2) == 1 and mod == m1 * m2
        x = next(v for v in range(mod) if v % m1 == a1 and v % m2 == a2)
        assert math.gcd(x, mod) == 1
        assert p.answer == str(pow(x, e, mod))
        lines = [s.content for s in p.steps]
        assert f"lemma: L_crt CRT gives x=={x} mod {mod}" in lines
        phi = sum(1 for k in range(1, mod) if math.gcd(k, mod) == 1)
        assert any(f"phi={phi}, exponent mod phi={e} mod {phi}={e % phi}" in ln for ln in lines), lines
        check = next(ln for ln in lines if ln.startswith("check:"))
        assert check.startswith(f"check: {x}^{e % phi} mod {mod}={p.answer};"), check
        instances.add((a1, m1, a2, m2, e))
    assert len(instances) >= 300  # 9 before D-73


def test_d73_no_surface_names_techniques_its_lane_does_not_use():
    names = {"crt_then_euler": "CRT and Euler", "residue_then_descent": "residue and descent",
             "lte_then_residue": "LTE and residue", "pell_then_modular": "Pell and parity"}
    hits = collections.Counter()
    for lane, techniques in names.items():
        for seed in SEEDS:
            q = _gen_23_12().generate(problem_type=lane, _rng=random.Random(seed)).question_template
            assert "valuation, residue, descent, or CRT" not in q, q
            if q.startswith("Assemble the "):
                assert q.startswith(f"Assemble the {techniques} leaves for "), q
                hits[lane] += 1
    assert set(hits) == set(names)  # the template is drawn in every lane


def test_d73_certifies_c3_and_refutes_a_wrong_power_residue():
    for seed in (1, 2, 3, 40, 77):
        p = _gen_23_12().generate(problem_type="crt_then_euler", _rng=random.Random(seed))
        report = build_certification_report(p, required_level="C3")
        assert report.accepted, (seed, report.checks)
        check = next(s.content for s in p.steps if s.content.startswith("check:"))
        good = int(p.answer)
        wrong = (good + 1) % int(re.search(r"mod (\d+)=", check).group(1))
        steps = tuple(dataclasses.replace(s, content=s.content.replace(f"={good};", f"={wrong};"))
                      if s.content == check else s for s in p.steps)
        bad = dataclasses.replace(p, steps=steps, answer=str(wrong))
        bad_report = build_certification_report(bad, required_level="C3")
        assert not bad_report.accepted, seed
        euler = [c for c in bad_report.checks if c.id == "nt_euler_power"]
        assert euler and euler[0].status.value == "refuted", (seed, bad_report.checks)


# ---------------------------------------------------------------- D-74 (band 15)


def _ns(stage: str, lane: str, number_at: int = 0) -> list:
    gen = GeneratorRegistry.get(GeneratorRegistry.for_stage(stage, instantiate=False)[0])
    out = []
    for seed in SEEDS:
        q = gen.generate(problem_type=lane, _rng=random.Random(seed)).question_template
        out.append(int(re.findall(r"\d+", q)[number_at]))
    return out


# (stage, lane, index of n among the question's numbers, smallest n drawn, largest n drawn)
_WIDE = [
    ("15.1", "at_least_one_fixed_point", 0, 0, CS.AT_LEAST_ONE_FIXED_MAX_N),
    ("15.4", "compositions_1_2_3", 0, 0, CS.CUT_SET_DECIDE_MAX_N),
    ("15.6", "turan_triangle_free_edges", 0, 0, CS.TURAN_MAX_N),
    ("15.7", "duplicate_residue", 0, 1, CS.DUPLICATE_RESIDUE_MAX_M),
    ("15.8", "complete_graph_edges", 0, 0, CS.COMPLETE_GRAPH_MAX_N),
    ("15.9", "derangements_inclusion_exclusion", 0, 0, CS.DERANGEMENT_IE_MAX_N),
    ("15.11", "formula", 0, 3, DS.DERANGEMENT_MAX_N),
    ("15.13", "formula", 0, 2, DS.CATALAN_MAX_N),
]


@pytest.mark.parametrize("stage,lane,at,lo,hi", _WIDE)
def test_d74_lane_draws_its_whole_range(stage, lane, at, lo, hi):
    ns = _ns(stage, lane, at)
    assert min(ns) == lo and max(ns) == hi, (min(ns), max(ns))
    assert len(set(ns)) >= min(hi - lo + 1, 60), len(set(ns))


def test_d74_perfect_matchings_draw_up_to_the_pair_bound():
    ns = _ns("15.8", "perfect_matchings")
    assert set(ns) == {2 * k for k in range(CS.MATCHING_MAX_PAIRS + 1)}


# Lanes whose Lean statement is decided by enumeration: (stage, lane, n getter, Lean cap, largest n).
def _tiling_n(q: str) -> int:
    return int(re.search(r"(?:1×|length-)(\d+)", q).group(1))


_CAPPED = [
    ("15.1", "named_people_not_adjacent", lambda q: int(re.findall(r"\d+", q)[0]), CS.PERM_DECIDE_MAX_N, CS.NOT_ADJACENT_MAX_N),
    ("15.3", "subsets_containing_marked_element", lambda q: int(re.findall(r"\d+", q)[0]), CS.SUBSET_DECIDE_MAX_N, CS.MARKED_SUBSET_MAX_N),
    ("15.4", "monomer_domino_tilings", _tiling_n, CS.CUT_SET_DECIDE_MAX_N, CS.TILING_MAX_N),
    ("15.10", "formula", lambda q: int(re.findall(r"\d+", q)[0]), 7, DS.NOT_FIRST_MAX_N),
]


@pytest.mark.parametrize("stage,lane,get_n,cap,hi", _CAPPED)
def test_d74_lean_capped_lanes_keep_most_draws_under_the_kernel_cap(stage, lane, get_n, cap, hi):
    gen = GeneratorRegistry.get(GeneratorRegistry.for_stage(stage, instantiate=False)[0])
    ns = [get_n(gen.generate(problem_type=lane, _rng=random.Random(s)).question_template) for s in SEEDS]
    over = sum(n > cap for n in ns)
    assert max(ns) == hi
    assert 0 < over < 0.5 * len(ns), (over, len(ns))  # the Lean block's exclude drops under half (STYLE §6.4)
    # the draws over the cap spread over their range: 143 of 400 draws hit 17-19 values each, or 60 of the 66
    # values of 15.3 (n = 15..80)
    assert len({n for n in ns if n > cap}) >= 0.85 * (hi - cap)


def test_d74_lean_caps_match_the_kernel_measurement():
    """The caps are measured (lean_check.sh on the 3070, 2026-10-06, 10 s kernel budget) and pinned:
    n! permutations at n = 8 took 38-86 s, 2^15 subsets 12.2 s, cut sets at n = 12 11.4-15.4 s."""
    assert (CS.PERM_DECIDE_MAX_N, CS.SUBSET_DECIDE_MAX_N, CS.CUT_SET_DECIDE_MAX_N) == (7, 14, 11)


_TOKEN_LANES = [
    ("15.1", "at_least_one_fixed_point"), ("15.1", "named_people_not_adjacent"),
    ("15.3", "subsets_containing_marked_element"), ("15.4", "monomer_domino_tilings"),
    ("15.4", "compositions_1_2_3"), ("15.6", "turan_triangle_free_edges"), ("15.7", "duplicate_residue"),
    ("15.8", "complete_graph_edges"), ("15.8", "perfect_matchings"), ("15.9", "derangements_inclusion_exclusion"),
    ("15.10", "formula"), ("15.11", "formula"), ("15.13", "formula"), ("23.12", "crt_then_euler"),
]


@pytest.fixture(scope="module")
def dsl_tokens():
    """Tokens of a draw through the training path (spin + format, StarCoder2, +1 EOS), as
    tests/generators/test_token_budget_repair.py measures them."""
    transformers = pytest.importorskip("transformers")
    from olympiad_data.core.formatter import ProblemFormatter
    from olympiad_data.core.tokenizer import create_special_tokens_dict
    from olympiad_data.language import PHRASE_BANKS
    from olympiad_data.language.spinner import WordSpinner

    try:
        tok = transformers.AutoTokenizer.from_pretrained("bigcode/starcoder2-15b")
    except Exception as exc:  # no cached tokenizer on this machine
        pytest.skip(f"StarCoder2 tokenizer unavailable: {exc}")
    tok.add_special_tokens(create_special_tokens_dict())
    fmt, spin = ProblemFormatter(), WordSpinner(PHRASE_BANKS, seed=0)
    return lambda p: len(tok(fmt.format(spin.spin_problem(p)).text, add_special_tokens=False)["input_ids"]) + 1


@pytest.mark.parametrize("stage,lane", _TOKEN_LANES)
def test_d74_widened_lanes_stay_under_the_512_token_ceiling(stage, lane, dsl_tokens):
    gen = GeneratorRegistry.get(GeneratorRegistry.for_stage(stage, instantiate=False)[0])
    worst = max(dsl_tokens(gen.generate(problem_type=lane, _rng=random.Random(s))) for s in range(800))
    assert worst <= 512, f"{stage} {lane}: {worst} tokens; shrink the instance bound, not the derivation"
