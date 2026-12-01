"""W-CP (Spec 03 T-605): the counting and probability ops of `ops/counting.py` (bands 15, 20 and 31).

- Parity: every emitter of every op prints the same text as the op's reference, on `OPS_PARITY_N` seeded questions
  (default 60; the gate runs 1,000), and every emitter applies to some input.
- The parity generators stay inside the ranges the real lanes draw (DESIGN-GUIDE N-55): every question number a
  parity case writes lies within the numbers the real lane's draws write at the same position (seeds 1-400).
- Real draws: every op lane of bands 15 and 31 compiles its real draws (the first 30 the lane's predicates keep)
  into programs that admission's own judge accepts against the DSL answer, on every variant.
- The band-20 beside exemplars: each program prints its record's guess.
- Each reference agrees with a value worked by hand (N-54).
- Each refusal is named: the instances the lanes exclude (an undefined probability, a p-value equal to α, an
  empty range, a polynomial (1 − x)^e) give no program.
- Falsification: an emitter with a real mistake (sample variance, a floor in place of the ceiling, necklaces
  without the rotations, the posterior of the wrong hypothesis) fails parity, and so does a wrong reference.
"""
from __future__ import annotations

import contextlib
import io
import os
import random
from fractions import Fraction
from pathlib import Path

import pytest

from olympiad_data.tool_records import admission as A
from olympiad_data.tool_records import emit as E
from olympiad_data.tool_records import family as F
from olympiad_data.tool_records import lane_spec as LS
from olympiad_data.tool_records.ops import compile as OC
from olympiad_data.tool_records.ops import counting  # noqa: F401  (the module under test)
from olympiad_data.tool_records.ops import registry as R
from olympiad_data.tool_records.ops import transcribe as TR
from olympiad_data.tool_records.pyexec import PyExecutor

from op_draws import judge_every_variant, op_lane
from test_parity import diversity_bar, parity_failures, parity_run

N_INPUTS = int(os.environ.get("OPS_PARITY_N", "60"))
TRACES = Path(__file__).resolve().parents[3] / "docs/specs/02-track-b-curriculum-and-rl/traces"
FILES = [TRACES / "band-15-combinatorics/strategy.md", TRACES / "band-15-combinatorics/deep-strategy.md",
         TRACES / "band-20-combinatorics/deep-strategy.md", TRACES / "band-31-probability/probability-stats.md"]
MINE = sorted(op.name for op in R.all_ops() if op.module == "counting")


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


def run(body: str) -> str:
    out = io.StringIO()
    with contextlib.redirect_stdout(out):
        exec(compile(body, "<record>", "exec"), {})  # noqa: S102  a compiled op program, no input
    return out.getvalue()


def reference(op_name: str, question: str, op_line: str) -> str:
    """The op's reference oracle on a question, through the transcriber (the path parity takes)."""
    atoms = TR.transcribe(question)
    args = [R.Arg(OC.atom_type(atoms.ref(r)), None, atoms.ref(r), None) for r in LS.parse_op_line(op_line).refs()]
    return R.lookup(op_name).reference(*args)


def test_the_module_registers_its_ops():
    assert MINE == sorted([
        "pigeonhole_load", "pigeonhole_force", "neg_power_coeff", "orderings", "necklaces", "cycle_colorings",
        "multisets", "distinct_partitions", "choose", "count_in_range", "union_probability", "conditional_probability",
        "bayes_posterior", "independent_events", "population_variance", "binomial_pmf", "geometric_pmf", "z_score",
        "hypothesis_decision", "covariance"])


# ---------------------------------------------------------------- parity


@pytest.mark.parametrize("name", MINE)
def test_every_emitter_prints_the_same_and_the_reference(ex, name):
    op = R.lookup(name)
    assert op.parity is not None and op.reference is not None
    failures, seen, _, n_questions = parity_run(op, ex, n=N_INPUTS)
    assert failures == [], failures[:3]
    assert max(seen) == len(op.python_emitters), (seen, len(op.python_emitters))  # every emitter ran on some input
    assert n_questions >= diversity_bar(op, N_INPUTS), n_questions  # the generator varies its inputs (capped by its space)


def _bound_numerals(body: str) -> list:
    """Statements that bind a bare numeral (`joint = 3`): the lint's L28 forbids them on records (§4.3 v2.1), and an
    admitted variant must not hold one either."""
    import ast

    out = []
    for node in ast.walk(ast.parse(body)):
        if isinstance(node, ast.Assign):
            v = node.value.operand if isinstance(node.value, ast.UnaryOp) else node.value
            if isinstance(v, ast.Constant) and isinstance(v.value, (int, float)):
                out.append(ast.unparse(node))
    return out


@pytest.mark.parametrize("name", MINE)
def test_no_program_binds_a_numeral(name):
    """The compiler folds a factor 1 out of a product (N-45); an emitter that binds that product must step aside."""
    op = R.lookup(name)
    rng = random.Random(f"{name}|numerals")
    for _ in range(200):
        c = R.case(op.parity(rng))
        lines = ([f"declare: {c.declare}"] if c.declare else []) + ([f"wording: {c.wording}"] if c.wording else [])
        for comp in OC.fill_variants(op_lane("x.1", "t", *lines, f"op: {c.op_line}"), c.question):
            assert _bound_numerals(comp.filled.body) == [], (c.question, comp.filled.body)


# The real lanes each op serves: (stage, lane, op line). The parity generator must not leave their number ranges.
REAL_RANGES = {
    "pigeonhole_load": [("15.7", "some_box_at_least")],
    "pigeonhole_force": [("15.7", "force_box_at_least_k")],
    "neg_power_coeff": [("15.14", "formula"), ("15.14", "edge")],
    "union_probability": [("31.2", "union_probability")],
    "conditional_probability": [("31.3", "conditional_probability")],
    "bayes_posterior": [("31.4", "bayes_update")],
    "independent_events": [("31.5", "event_independence")],
    "population_variance": [("31.7", "variance_exact")],
    "binomial_pmf": [("31.8", "binomial_distribution")],
    "geometric_pmf": [("31.9", "geometric_distribution_lite")],
    "z_score": [("31.11", "z_score_normalization")],
    "hypothesis_decision": [("31.13", "hypothesis_test_arithmetic")],
    "covariance": [("31.14", "correlation_covariance")],
}


def _numbers(question: str) -> list:
    """The question's numbers as values (the lane predicates' `n`; unsigned: a sign is read by the transcriber)."""
    return [Fraction(x.merged) for x in LS.question_numbers(question)]


@pytest.mark.parametrize("name", sorted(REAL_RANGES))
def test_parity_stays_inside_the_real_lanes_ranges(drawer, name):
    """N-55: per position, every number a parity question writes lies in [min, max] of the real draws' numbers.
    (The band-20 ops serve beside lanes only: their parity draws the generator's (n, colors) ranges, see each
    generator's docstring.)"""
    real = []
    for stage, lane in REAL_RANGES[name]:
        real += [_numbers(d.question) for s in range(1, 401) if (d := drawer.draw_lane(stage, lane, s)) is not None]
    width = max(len(x) for x in real)
    lo = [min(x[i] for x in real if len(x) > i) for i in range(width)]
    hi = [max(x[i] for x in real if len(x) > i) for i in range(width)]
    rng = random.Random(f"{name}|ranges")
    for _ in range(300):
        q = R.case(R.lookup(name).parity(rng)).question
        nums = _numbers(q)
        assert len(nums) <= width, (q, nums)
        bad = [(i, v) for i, v in enumerate(nums) if not lo[i] <= v <= hi[i]]
        assert bad == [], (q, bad, list(zip(lo, hi)))


# ---------------------------------------------------------------- real draws, every variant admitted

REAL_LANES = [
    ("15.1", "not_divisible_count"), ("15.1", "at_least_one_fixed_point"), ("15.1", "named_people_not_adjacent"),
    ("15.3", "subsets_containing_marked_element"), ("15.3", "lattice_paths"), ("15.4", "monomer_domino_tilings"),
    ("15.7", "some_box_at_least"), ("15.7", "force_box_at_least_k"), ("15.8", "complete_graph_edges"),
    ("15.8", "perfect_matchings"), ("15.9", "three_divisibility_sets"), ("15.9", "derangements_inclusion_exclusion"),
    ("15.10", "formula"), ("15.11", "edge"), ("15.13", "small_oracle"), ("15.14", "witness"), ("15.14", "edge"),
    ("31.2", "union_probability"), ("31.3", "conditional_probability"), ("31.4", "bayes_update"),
    ("31.5", "event_independence"), ("31.7", "variance_exact"), ("31.8", "binomial_distribution"),
    ("31.9", "geometric_distribution_lite"), ("31.11", "z_score_normalization"),
    ("31.13", "hypothesis_test_arithmetic"), ("31.14", "correlation_covariance"),
]


@pytest.mark.parametrize("stage,lane_name", REAL_LANES, ids=[f"{s}/{n}" for s, n in REAL_LANES])
def test_every_variant_of_every_kept_real_draw_is_admitted(fam, drawer, ex, stage, lane_name):
    """The shipped lane block (the family file's), on the first 30 real draws its predicates keep. Every draw is
    tried, whichever tool a dual lane's key picks: the Python block must serve all of them."""
    lane = fam.blocks[(stage, lane_name)]["python"]
    assert lane.op_lines, f"{stage} {lane_name} is not an op lane"
    seeds = []
    for s in range(1, 401):
        d = drawer.draw_lane(stage, lane_name, s)
        if d is not None and A.predicate_hit(lane, d) is None:
            seeds.append(s)
        if len(seeds) == 30:
            break
    judged = judge_every_variant(drawer, ex, lane, stage, lane_name, seeds)
    assert len(judged) == 30
    bad = [(j.seed, j.question, j.variants) for j in judged if not j.admitted]
    assert bad == [], bad[:2]


def test_the_band_20_beside_programs_print_their_guess(fam):
    """Each band-20 beside record of an op lane: the lane's every variant prints the record's guess."""
    seen = 0
    for e in fam.exemplars:
        if not e.stage.startswith("20.") or e.source != "beside":
            continue
        lane = fam.blocks[(e.stage, e.lane)]["python"]
        if not lane.op_lines:
            continue
        guess = E.guess_of(e.guess).replace(",", "")
        prints = {run(c.filled.body).strip() for c in OC.fill_variants(lane, e.question)}
        assert prints == {guess}, (e.stage, e.question, prints, guess)
        seen += 1
    assert seen == 9


# ---------------------------------------------------------------- references against hand values (N-54)


@pytest.mark.parametrize("op_name,question,op_line,value", [
    ("pigeonhole_load", "38 objects are placed into 4 boxes. What load is guaranteed in some box?", "pigeonhole_load(n1, n2)", "10"),
    ("pigeonhole_load", "12 objects are placed into 4 boxes. What load is guaranteed in some box?", "pigeonhole_load(n1, n2)", "3"),
    ("pigeonhole_force", "With 3 boxes, how many objects force some box to hold at least 3?", "pigeonhole_force(n1, n2)", "7"),
    ("neg_power_coeff", "Find $[x^{11}]\\,(1-x)^{-2}$.", "neg_power_coeff(n1, n2, n3)", "12"),
    ("neg_power_coeff", "Find $[x^{4}]\\,(1-x)^{-3}$.", "neg_power_coeff(n1, n2, n3)", "15"),
    ("orderings", "In how many ways can 5 non-attacking rooks be placed on an 5×5 board?", "orderings(n1)", "120"),
    ("necklaces", "6 beads are arranged in a circle and each is painted with one of 2 colors. How many color patterns are "
     "there, counting two patterns the same when one is a rotation of the other?", "necklaces(n1, n2)", "14"),
    ("necklaces", "4 beads are arranged in a circle and each is painted with one of 3 colors. How many color patterns are "
     "there, counting two patterns the same when one is a rotation of the other?", "necklaces(n1, n2)", "24"),
    ("cycle_colorings", "In how many ways can the 4 vertices of a cycle be colored with 3 colors so that no two adjacent "
     "vertices share a color?", "cycle_colorings(n1, n2)", "18"),
    ("cycle_colorings", "In how many ways can the 5 vertices of a cycle be colored with 2 colors so that no two adjacent "
     "vertices share a color?", "cycle_colorings(n1, n2)", "0"),
    ("multisets", "In how many ways can 4 identical balls be placed into 3 distinct boxes?", "multisets(n1, n2)", "15"),
    ("distinct_partitions", "In how many ways can 6 be written as a sum of distinct positive integers, disregarding order?",
     "distinct_partitions(n1)", "4"),
    ("distinct_partitions", "In how many ways can 10 be written as a sum of distinct positive integers, disregarding order?",
     "distinct_partitions(n1)", "10"),
    ("choose", "A set has 6 elements. How many 3-element subsets does it have?", "choose(n1, n2)", "20"),
    ("count_in_range", "How many integers lie in the range from 5 to 9, inclusive?", "count_in_range(n1, n2)", "5"),
    ("union_probability", "Compute P(A∪B) from the finite event counts. Data: |Ω|=10; |A|=4; |B|=5; |A∩B|=2.",
     "union_probability(n1, n2, n3, n4)", "7/10"),
    ("conditional_probability", "Compute the conditional probability P(A|B). Data: |A∩B|=2; |B|=6.",
     "conditional_probability(n1, n2)", "1/3"),
    ("bayes_posterior", "Compute the finite Bayes posterior P(A∣D) for hypothesis A. Data: prior=[1,3]; likelihood=[3,1].",
     "bayes_posterior(d1, d2)", "1/2"),
    ("bayes_posterior", "Compute the finite Bayes posterior P(A∣D) for hypothesis A. Data: prior=[1,1]; likelihood=[0,4].",
     "bayes_posterior(d1, d2)", "0"),
    ("independent_events", "Decide whether the two finite events A and B are independent. Data: |Ω|=12; |A|=6; |B|=4; |A∩B|=2.",
     "independent_events(n1, n2, n3, n4)", "independent"),
    ("independent_events", "Decide whether the two finite events A and B are independent. Data: |Ω|=12; |A|=6; |B|=4; |A∩B|=3.",
     "independent_events(n1, n2, n3, n4)", "dependent"),
    ("population_variance", "Compute the exact population variance of the finite list. Data: values=[1,2,3].",
     "population_variance(d1)", "2/3"),
    ("population_variance", "Compute the exact population variance of the finite list. Data: values=[4,4,4].",
     "population_variance(d1)", "0"),
    ("binomial_pmf", "Compute the exact binomial probability P(X=k). Data: n=3; k=1; p=1/2.", "binomial_pmf(n1, n2, n3, n4)", "3/8"),
    ("geometric_pmf", "Compute the first-success geometric probability P(X=k). Data: k=3; p=1/3.", "geometric_pmf(n1, n2, n3)", "4/27"),
    ("z_score", "Compute the z-score z=(x−μ)/σ. Data: x=-3; μ=5; σ=4.", "z_score(n1, n2, n3)", "-2"),
    ("hypothesis_decision", "Compare the p-value to the significance threshold α. Data: p=3/100; α=1/20.",
     "hypothesis_decision(n1, n2, n3, n4)", "reject"),
    ("hypothesis_decision", "Compare the p-value to the significance threshold α. Data: p=7/100; α=1/20.",
     "hypothesis_decision(n1, n2, n3, n4)", "fail_to_reject"),
    ("covariance", "Compute the exact covariance Cov(x,y) of the paired sample. Data: xs=[1,2,3]; ys=[2,4,6].",
     "covariance(d1, d2)", "4/3"),
    ("covariance", "Compute the exact covariance Cov(x,y) of the paired sample. Data: xs=[1,2,3]; ys=[3,2,1].",
     "covariance(d1, d2)", "-2/3"),
])
def test_reference_and_programs_are_the_hand_value(op_name, question, op_line, value):
    assert reference(op_name, question, op_line) == value
    prints = {run(c.filled.body) for c in OC.fill_variants(op_lane("x.1", "t", f"op: {op_line}"), question)}
    assert prints == {value + "\n"}


# ---------------------------------------------------------------- refusals


@pytest.mark.parametrize("question,op_line,why", [
    ("Compute the conditional probability P(A|B). Data: |A∩B|=0; |B|=0.", "conditional_probability(n1, n2)", "|B|"),
    ("Compute the finite Bayes posterior P(A∣D) for hypothesis A. Data: prior=[1,2]; likelihood=[0,0].",
     "bayes_posterior(d1, d2)", "probability 0"),
    ("Compute the z-score z=(x−μ)/σ. Data: x=3; μ=1; σ=0.", "z_score(n1, n2, n3)", "σ"),
    ("Compare the p-value to the significance threshold α. Data: p=1/20; α=5/100.", "hypothesis_decision(n1, n2, n3, n4)",
     "tie rule"),
    ("A set has 3 elements. How many 5-element subsets does it have?", "choose(n1, n2)", "subset"),
    ("How many integers lie in the range from 9 to 5, inclusive?", "count_in_range(n1, n2)", "empty"),
    ("Find $[x^{4}]\\,(1-x)^{3}$.", "neg_power_coeff(n1, n2, n3)", "not negative"),
    ("Find $[x^{4}]\\,(2-x)^{-3}$.", "neg_power_coeff(n1, n2, n3)", "not 1 − x"),
    ("38 objects are placed into 1 boxes. What load is guaranteed in some box?", "pigeonhole_load(n1, n2)", "box count"),
    ("Compute the exact population variance of the finite list. Data: values=[1,2].", "population_variance(d1)", "not 3"),
])
def test_an_instance_the_lanes_exclude_has_no_program(question, op_line, why):
    with pytest.raises(OC.CompileError) as err:
        OC.fill_variants(op_lane("x.1", "t", f"op: {op_line}"), question)
    assert err.value.code == "no_emitter" and why in err.value.detail, err.value.detail


# ---------------------------------------------------------------- falsification


def _with_emitter(base: str, name: str, emitter: R.Emitter, reference=None) -> R.Op:
    good = R.lookup(base)

    def parity(rng):
        c = R.case(good.parity(rng))
        return R.Case(c.question, name + c.op_line[len(base):], c.declare, c.wording)
    emitters = good.python_emitters + (emitter,) if emitter is not None else good.python_emitters
    return R.Op(name, good.params, good.result_type, emitters, good.comparator, good.why, good.words, parity,
                reference or good.reference, module="test")


def _disagrees(ex, base: str, emitter: R.Emitter | None, reference=None) -> list:
    name = f"{base}_broken"
    try:
        R.register(lambda: _with_emitter(base, name, emitter, reference))
        failures, _, _ = parity_failures(R.lookup(name), ex, n=40)
    finally:
        R.unregister(name)
    return failures


def test_parity_catches_the_sample_variance(ex):
    def sample(values):
        return R.Prog((f"values = {values.ordered()}",),
                      "Fraction(len(values) * sum(v ** 2 for v in values) - sum(values) ** 2, len(values) * (len(values) - 1))")
    assert any("emitters disagree" in f[2] for f in _disagrees(ex, "population_variance", R.Emitter("n - 1", sample)))


def test_parity_catches_a_floor_in_place_of_the_ceiling(ex):
    def floor(n, k):
        return R.Prog((), f"{n.py} // {k.py}")
    assert any("emitters disagree" in f[2] for f in _disagrees(ex, "pigeonhole_load", R.Emitter("floor", floor)))


def test_parity_catches_necklaces_without_the_rotations(ex):
    def every(n, c):
        return R.Prog((), f"{c.py} ** {n.py} // {n.py}")
    assert any("emitters disagree" in f[2] for f in _disagrees(ex, "necklaces", R.Emitter("c^n / n", every)))


def test_parity_catches_the_posterior_of_the_wrong_hypothesis(ex):
    def other(prior, likelihood):
        return R.Prog((f"joint = [p * l for p, l in zip({prior.ordered()}, {likelihood.ordered()})]",),
                      "Fraction(joint[1], sum(joint))")
    assert any("emitters disagree" in f[2] for f in _disagrees(ex, "bayes_posterior", R.Emitter("joint[1]", other)))


def test_parity_catches_a_wrong_reference(ex):
    """The reference is a separate route: an off-by-one reference fails even when every emitter agrees."""
    good = R.lookup("distinct_partitions").reference
    failures = _disagrees(ex, "distinct_partitions", None, lambda n: str(int(good(n)) + 1))
    assert failures and all("reference" in f[2] for f in failures)
