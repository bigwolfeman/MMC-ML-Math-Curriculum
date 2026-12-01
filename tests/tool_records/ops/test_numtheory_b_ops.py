"""W-API2: the number-theory Python ops of `ops/numtheory_b.py` (maintainer ruling 6, 2026-11-06: number theory in Python).

- Parity: every emitter of every op prints the same text as the op's reference, on `OPS_PARITY_N` seeded questions
  (default 60; the gate runs 1,000); every emitter applies to some input; the generator varies its inputs.
- Shapes: each op writes at least one program shape per emitter (`api_surface.program_shape`).
- Real draws: the Python block of each dual lane compiles real draws (seeds 1-400, the first 30 its key picks for
  Python and its predicates keep) into programs that admission's own judge accepts, every variant.
- Each reference agrees with a value worked by hand (N-54), and every emitter prints it.
- Each refusal is named.
- Falsification: an emitter with a real mistake and a wrong reference each fail parity.
"""
from __future__ import annotations

import os
import random
from pathlib import Path

import pytest

from olympiad_data.tool_records import admission as A
from olympiad_data.tool_records import api_surface as API
from olympiad_data.tool_records import family as F
from olympiad_data.tool_records import lane_spec as LS
from olympiad_data.tool_records.ops import compile as OC
from olympiad_data.tool_records.ops import numtheory_b  # noqa: F401  (the module under test)
from olympiad_data.tool_records.ops import registry as R
from olympiad_data.tool_records.ops import transcribe as TR
from olympiad_data.tool_records.pyexec import PyExecutor

from op_draws import judge_every_variant, op_lane
from test_parity import diversity_bar, parity_failures, parity_run

N_INPUTS = int(os.environ.get("OPS_PARITY_N", "60"))
TRACES = Path(__file__).resolve().parents[3] / "docs/specs/02-track-b-curriculum-and-rl/traces"
FILES = [TRACES / "band-24-27-proof-machinery/proof-machinery-siblings.md",
         TRACES / "band-50-52-rounded-closure/rounded-closure-c.md"]
MINE = sorted(op.name for op in R.all_ops() if op.module == "numtheory_b")
LANES = [("25.16", "least_composite_witness"), ("26.15", "smallest_prime_factor"),
         ("50.2.3", "rounded_closure_50_2_3"), ("51.4", "rounded_closure_51_4")]


@pytest.fixture(scope="module")
def ex():
    with PyExecutor(2) as x:
        yield x


@pytest.fixture(scope="module")
def drawer():
    from olympiad_data.tool_records.draw import Drawer

    return Drawer(1.0)


@pytest.fixture(scope="module")
def fam():
    return F.load_family(FILES)


def reference(op_name: str, question: str, op_line: str) -> str:
    """The op's reference oracle on a question, through the transcriber (the path parity takes)."""
    atoms = TR.transcribe(question)
    args = [R.Arg(OC.atom_type(atoms.ref(r)), None, atoms.ref(r), None) for r in LS.parse_op_line(op_line).refs()]
    return R.lookup(op_name).reference(*args)


def test_the_module_registers_its_ops():
    assert MINE == ["least_nonprime_witness", "sigma_of_product", "smallest_prime_factor", "subgroup_index",
                    "tau_of_product"]
    assert [len(R.lookup(n).python_emitters) for n in MINE] == [2, 2, 3, 3, 2]  # W-LIBFIRST: smallest_prime_factor lost its two scans


def test_the_stages_are_dual():
    """Ruling 6: the number-theory hosts may hold a Python block beside the Lean block (STYLE §6.1)."""
    for stage in ("25.16", "26.15", "50.2.3", "51.4"):
        assert LS.dual_allowed(stage), stage
    for stage in ("25.15", "26.14", "50.2.2", "51.5"):
        assert not LS.dual_allowed(stage), stage


@pytest.mark.parametrize("name", MINE)
def test_every_emitter_prints_the_same_and_the_reference(ex, name):
    op = R.lookup(name)
    failures, seen, _, n_questions = parity_run(op, ex, N_INPUTS)
    assert failures == [], failures[:3]
    assert max(seen) == len(op.python_emitters), seen  # every emitter applied to some input
    assert n_questions >= diversity_bar(op, N_INPUTS), n_questions


@pytest.mark.parametrize("name", MINE)
def test_a_program_shape_per_emitter(name):
    op = R.lookup(name)
    rng = random.Random(f"{name}|shapes")
    shapes = set()
    for _ in range(30):
        c = R.case(op.parity(rng))
        for comp in OC.fill_variants(op_lane("x.1", "parity", f"op: {c.op_line}"), c.question):
            shapes.add(API.program_shape(comp.filled.body))
    assert len(shapes) >= len(op.python_emitters), shapes


@pytest.mark.parametrize("stage,lane", LANES)
def test_the_lane_block_admits_its_real_draws(ex, drawer, fam, stage, lane):
    block = fam.blocks[(stage, lane)]["python"]
    seeds = []
    for seed in range(1, 401):
        if LS.DrawKey(stage, lane, seed, True).tool() != "python":
            continue
        d = drawer.draw_lane(stage, lane, seed)
        if d is None or A.predicate_hit(block, d) is not None:
            continue
        seeds.append(seed)
        if len(seeds) == 30:
            break
    assert len(seeds) >= 20, seeds
    judged = judge_every_variant(drawer, ex, block, stage, lane, seeds)
    bad = [(j.seed, j.question, [v[1:] for v in j.variants if v[1] is not None]) for j in judged if not j.admitted]
    assert bad == [], bad[:3]


@pytest.mark.parametrize("op_name,question,op_line,want", [
    # 285 = 3 · 5 · 19
    ("smallest_prime_factor", "What is the least prime dividing 285?", "smallest_prime_factor(n1)", "3"),
    # 1711 = 29 · 59 (no prime below 29 divides it)
    ("smallest_prime_factor", "Descend from the composite 1,711 to its smallest prime factor: which prime is it?",
     "smallest_prime_factor(n1)", "29"),
    # Euler's n² + n + 41: prime for n = 0..39, 40² + 40 + 41 = 41²
    ("least_nonprime_witness", "Find the least natural number n for which $n^2+n+41$ is composite.",
     "least_nonprime_witness(m1)", "40"),
    # 149, 157, 167, 179, 193 are prime; 5² + 35 + 149 = 209 = 11 · 19
    ("least_nonprime_witness", "What is the smallest natural n such that $n^2+7n+149$ is not prime?",
     "least_nonprime_witness(m1)", "5"),
    # φ(7) = 6, ord₇(6) = 2 (6 ≡ −1)
    ("subgroup_index", "Index of the subgroup generated by 6 modulo 7. Data: a=6, n=7.", "subgroup_index(n1, n2)",
     "3"),
    # φ(18) = 6, 5 is a primitive root mod 18: 5, 7, 17, 13, 11, 1
    ("subgroup_index", "Index of the subgroup generated by 5 modulo 18. Data: a=5, n=18.", "subgroup_index(n1, n2)",
     "1"),
    # 392 = 2³ · 7²: (3 + 1)(2 + 1)
    ("tau_of_product", "Compute τ of the coprime product m·n. Data: m=8, n=49 (coprime).", "tau_of_product(n1, n2)",
     "12"),
    # 20: 1 + 2 + 4 + 5 + 10 + 20
    ("sigma_of_product", "Compute σ of the coprime product m·n. Data: m=4, n=5 (coprime).",
     "sigma_of_product(n1, n2)", "42"),
])
def test_references_agree_with_hand_values(ex, op_name, question, op_line, want):
    assert reference(op_name, question, op_line) == want
    bodies = [c.filled.body for c in OC.fill_variants(op_lane("x.1", "t", f"op: {op_line}"), question)]
    assert [r.out for r in ex.run_many(bodies)] == [want + "\n"] * len(bodies)


@pytest.mark.parametrize("question,op_line,code", [
    # 97 is prime: the question states a composite
    ("What is the least prime dividing 97?", "smallest_prime_factor(n1)", "no_emitter"),
    # gcd(3, 9) = 3: 3 is no unit mod 9
    ("Index of the subgroup generated by 3 modulo 9. Data: a=3, n=9.", "subgroup_index(n1, n2)", "no_emitter"),
    # 4 and 6 are not coprime
    ("Compute τ of the coprime product m·n. Data: m=4, n=6 (coprime).", "tau_of_product(n1, n2)", "no_emitter"),
])
def test_refusals_are_named(question, op_line, code):
    with pytest.raises(OC.CompileError) as exc:
        OC.fill_variants(op_lane("x.1", "t", f"op: {op_line}"), question)
    assert exc.value.code == code, exc.value


def _variant(base: str, name: str, emitters: tuple, ref=None) -> R.Op:
    good = R.lookup(base)

    def parity(rng):
        c = R.case(good.parity(rng))
        return R.Case(c.question, name + c.op_line[len(base):], c.declare, c.wording)
    return R.Op(name, good.params, good.result_type, emitters, good.comparator, good.why, good.words, parity,
                ref or good.reference, module="numtheory_b_test")


def test_parity_catches_the_largest_prime_factor(ex):
    """Falsification: `max(sympy.primefactors(N))` is the largest prime factor, not the least."""
    def wrong(N):
        return R.Prog((), f"max(sympy.primefactors({numtheory_b._spf_n(N)}))")
    try:
        R.register(lambda: _variant("smallest_prime_factor", "smallest_prime_factor_broken",
                                    R.lookup("smallest_prime_factor").python_emitters + (R.Emitter("max", wrong),)))
        failures, _, _ = parity_failures(R.lookup("smallest_prime_factor_broken"), ex, n=40)
        assert any("emitters disagree" in f[2] for f in failures), failures[:2]
    finally:
        R.unregister("smallest_prime_factor_broken")


def test_parity_catches_a_wrong_reference(ex):
    """Falsification of the oracle: the order of a instead of the index φ(n) / ord."""
    def wrong(a, n):
        av, nv = numtheory_b._int(a, 1), numtheory_b._int(n, 2)
        return str(next(k for k in range(1, nv) if pow(av, k, nv) == 1))
    try:
        R.register(lambda: _variant("subgroup_index", "subgroup_index_wrong_ref",
                                    R.lookup("subgroup_index").python_emitters, ref=wrong))
        failures, _, _ = parity_failures(R.lookup("subgroup_index_wrong_ref"), ex, n=40)
        assert any("reference" in f[2] for f in failures), failures[:2]
    finally:
        R.unregister("subgroup_index_wrong_ref")
