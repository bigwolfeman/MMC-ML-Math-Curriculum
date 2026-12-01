"""Parity of every registered op (Spec 03 §3.3 `parity`, gate SEED; T-306).

For each op, its seeded generator writes questions in the shape the op
serves; the transcriber reads them (the real path); every emitter is compiled
and run in pyexec. All emitters must print the same text, and that text must
equal the op's `reference`, computed in-process from the argument values
(the oracle of an op with one emitter, whose parity is otherwise empty).

Every compiled program also passes the emitter's static checks
(`emit.python_checks`: canonical print, no float, L30 grounding, L93 letters,
L94 API manifest) and holds no `.args` read or double sign
(`registry.program_problems`, DESIGN-GUIDE N-27, N-38).

`N_INPUTS` questions per op by default; the T-306 gate runs 1,000
(`OPS_PARITY_N=1000`).
"""
from __future__ import annotations

import collections
import functools
import json
import os
import random

import pytest

from olympiad_data.tool_records import emit as E
from olympiad_data.tool_records import lane_spec as LS
from olympiad_data.tool_records.ops import compile as OC
from olympiad_data.tool_records.ops import registry as R
from olympiad_data.tool_records.ops import transcribe as TR
from olympiad_data.tool_records.pyexec import PyExecutor

from op_draws import op_lane

N_INPUTS = int(os.environ.get("OPS_PARITY_N", "60"))
# A seeded generator over a finite shape space saturates: at N = 1,000 an op whose real lanes draw from a few
# hundred questions cannot reach 800 distinct ones. "The generator varies its inputs" means at least this many
# distinct questions (or 80% of N when N is small).
DISTINCT_FLOOR = 150


_SPACE_DRAWS = 20_000


@functools.lru_cache(maxsize=None)
def _question_frequencies(name: str) -> tuple:
    """How often the parity generator of op `name` writes each question in 20,000 seeded draws (it saturates)."""
    op = R.lookup(name)
    rng = random.Random(f"{op.name}|space")
    return tuple(collections.Counter(R.case(op.parity(rng)).question for _ in range(_SPACE_DRAWS)).values())


def question_space(op: R.Op) -> int:
    """How many distinct questions the parity generator writes at most (measured by saturation)."""
    return len(_question_frequencies(op.name))


def diversity_bar(op: R.Op, n: int) -> float:
    """The least number of distinct questions n parity draws must reach: 80% of n, at most DISTINCT_FLOOR, and at
    most 80% of what n draws from the generator's own measured distribution reach on average,
    sum over questions q of 1 - (1 - p_q)^n. The last cap binds only for an op whose real lanes write few questions
    or favour some (N-55: parity inputs stay inside the real lanes' range); for a uniform generator over S
    questions it is S (1 - (1 - 1/S)^n)."""
    expected = sum(1 - (1 - c / _SPACE_DRAWS) ** n for c in _question_frequencies(op.name))
    return min(0.8 * n, DISTINCT_FLOOR, 0.8 * expected)
REPORT = os.environ.get("OPS_PARITY_REPORT")  # a JSON-lines file: per op, inputs, distinct questions, programs


@pytest.fixture(scope="module")
def ex():
    with PyExecutor(2) as x:
        yield x


def parity_lane(c: R.Case):
    """The op lane a parity case describes: its `declare:` and `wording:` lines, then the op line."""
    lines = [f"declare: {c.declare}"] if c.declare else []
    lines += [f"wording: {c.wording}"] if c.wording else []
    return op_lane("x.1", "parity", *lines, f"op: {c.op_line}")


def parity_failures(op: R.Op, ex, n: int = N_INPUTS, seed: int = 0) -> tuple:
    """(failures, variant counts seen, distinct programs run) over n seeded questions
    (test_parity_arith_nt.py unpacks these three)."""
    failures, seen, n_bodies, _ = parity_run(op, ex, n, seed)
    return failures, seen, n_bodies


def parity_run(op: R.Op, ex, n: int = N_INPUTS, seed: int = 0) -> tuple:
    """(failures, variant counts seen, distinct programs run, distinct questions) over n seeded questions."""
    rng = random.Random(f"{op.name}|{seed}")
    jobs, failures, questions = [], [], set()
    for _ in range(n):
        c = R.case(op.parity(rng))
        questions.add(c.question)
        lane = parity_lane(c)
        compiled = OC.fill_variants(lane, c.question)
        for comp in compiled:
            try:
                E.python_checks(comp.filled, c.question, lane.wording() | set(comp.consumed))
            except E.EmitError as exc:
                failures.append((c.question, comp.filled.body, f"static check {exc.code}: {exc.detail}"))
            for p in R.program_problems(comp.filled.body):
                failures.append((c.question, comp.filled.body, f"program problem: {p}"))
        atoms = TR.transcribe(c.question, **lane.declarations())
        ref_args = []
        for ref in LS.parse_op_line(c.op_line).refs():
            a = atoms.ref(ref)
            ref_args.append(R.Arg(OC.atom_type(a), None, a, None))
        expected = op.reference(*ref_args) if op.reference else None
        jobs.append((c.question, [comp.filled.body for comp in compiled], expected))
    bodies = sorted({b for _, bs, _ in jobs for b in bs})
    out = {b: r for b, r in zip(bodies, ex.run_many(bodies))}
    seen = set()
    for question, bs, expected in jobs:
        seen.add(len(bs))
        prints = []
        for b in bs:
            r = out[b]
            if not r.ok:
                failures.append((question, b, f"exit {r.rc}: {r.exc or r.err[:120]}"))
            prints.append(r.out)
        if len(set(prints)) != 1:
            failures.append((question, bs, f"emitters disagree: {prints}"))
        elif expected is not None and prints[0] != expected + "\n":
            failures.append((question, bs, f"prints {prints[0]!r}, reference {expected!r}"))
    return failures, seen, len(bodies), len(questions)


# arith and numtheory: test_parity_arith_nt.py (S3-3N)
@pytest.mark.parametrize("name", [op.name for op in R.all_ops() if op.module in {"algebra", "equations", "discrete"}])
def test_every_emitter_of_every_op_prints_the_same_and_the_reference(ex, name):
    op = R.lookup(name)
    assert op.parity is not None and op.reference is not None, f"{name}: every op has a parity generator and a reference"
    failures, seen, n_bodies, n_questions = parity_run(op, ex)
    if REPORT:
        with open(REPORT, "a") as fh:
            fh.write(json.dumps({"op": name, "inputs": N_INPUTS, "distinct_questions": n_questions,
                                 "distinct_programs": n_bodies, "emitters": len(op.python_emitters),
                                 "failures": len(failures)}) + "\n")
    assert failures == [], failures[:3]
    assert max(seen) == len(op.python_emitters), (seen, len(op.python_emitters))  # every emitter ran
    assert n_questions >= diversity_bar(op, N_INPUTS), n_questions  # the generator varies its inputs


def test_parity_catches_a_broken_emitter(ex):
    """Falsification: an emitter that forgets to expand must fail parity."""
    good = R.lookup("expand")
    broken = R.Emitter("forgets to expand", lambda e: R.Prog((), f"sympy.factor({e.py})"))
    try:
        @R.register
        def expand_broken() -> R.Op:
            return R.Op("expand_broken", good.params, good.result_type, good.python_emitters + (broken,), good.comparator,
                        good.why, good.words, lambda rng: R.Case(R.case(good.parity(rng)).question, "expand_broken(m1)",
                                                                 declare="functions=none"), good.reference)

        failures, _, _ = parity_failures(R.lookup("expand_broken"), ex, n=20)
        assert any("emitters disagree" in f[2] for f in failures)
    finally:
        R.unregister("expand_broken")


def test_parity_catches_a_wrong_single_emitter(ex):
    """Falsification of the reference oracle: one emitter, wrong for every input."""
    good = R.lookup("set_ops")
    swapped = R.Emitter("swaps the difference", lambda L, R_: R.Prog((f"L = {L.py}", f"R = {R_.py}"), "(L | R, L & R, R - L)"))
    try:
        @R.register
        def set_ops_broken() -> R.Op:
            return R.Op("set_ops_broken", good.params, good.result_type, (swapped,), good.comparator, good.why, good.words,
                        lambda rng: (good.parity(rng)[0], "set_ops_broken(d1, d2)"), good.reference)

        failures, _, _ = parity_failures(R.lookup("set_ops_broken"), ex, n=20)
        assert any("reference" in f[2] for f in failures)
    finally:
        R.unregister("set_ops_broken")


def _variant_op(base: str, name: str, emitter: R.Emitter) -> R.Op:
    """`base` with one more emitter, its parity questions re-pointed at `name`."""
    good = R.lookup(base)

    def parity(rng):
        c = R.case(good.parity(rng))
        return R.Case(c.question, name + c.op_line[len(base):], c.declare, c.wording)
    return R.Op(name, good.params, good.result_type, good.python_emitters + (emitter,), good.comparator, good.why,
                good.words, parity, good.reference)


def test_parity_catches_a_wrong_set_of_reals(ex):
    """Falsification on a set of reals: an inequality emitter that solves the
    reversed relation (the complement) must fail parity."""
    def complement(r, v):
        return R.Prog((), f"sympy.Complement(sympy.S.Reals, sympy.solveset({r.py}, {v.atom.name}, sympy.S.Reals))")
    try:
        R.register(lambda: _variant_op("solve_inequality", "solve_inequality_broken", R.Emitter("complement", complement)))
        failures, _, _ = parity_failures(R.lookup("solve_inequality_broken"), ex, n=20)
        assert any("emitters disagree" in f[2] for f in failures)
    finally:
        R.unregister("solve_inequality_broken")


def test_parity_refuses_a_double_minus(ex):
    """Falsification of the N-38 scan: an other_root emitter that writes `- -r` for a negative
    t coefficient prints the right value and must still fail parity."""
    def double_minus(eq, r):
        t = R.letters(eq.node)[0]
        p = eq.sides[0]
        return R.Prog((), f"-({p}).coeff({t}, 1) - {r.py}", consumed=("0",))

    def parity(rng):
        while True:
            c = R.case(R.lookup("other_root").parity(rng))
            if "from root" in c.question:
                return R.Case(c.question.replace("from root ", "from root −"), "other_root_broken" + c.op_line[len("other_root"):])
    try:
        good = R.lookup("other_root")
        R.register(lambda: R.Op("other_root_broken", good.params, good.result_type,
                                (R.Emitter("double minus", double_minus),), good.comparator, good.why, good.words, parity,
                                None))
        failures, _, _ = parity_failures(R.lookup("other_root_broken"), ex, n=10)
        assert failures and all("double sign" in f[2] for f in failures), failures[:2]
    finally:
        R.unregister("other_root_broken")


def test_parity_refuses_a_name_the_api_manifest_does_not_keep(ex):
    """Falsification of the L94 check: `(e).expand()` prints the right value, and the
    manifest does not keep the member `.expand` (the reason algebra.py registers no such emitter)."""
    try:
        R.register(lambda: _variant_op("expand", "expand_member", R.Emitter(
            "(e).expand()", lambda e: R.Prog((), R.expr(f"({e.py}).expand()")))))
        failures, _, _ = parity_failures(R.lookup("expand_member"), ex, n=10)
        assert failures and all("api_not_kept" in f[2] or "L94" in f[2] for f in failures), failures[:2]
    finally:
        R.unregister("expand_member")


# Ops whose parity generator writes fewer than DISTINCT_FLOOR questions, with the space measured 2026-10-06 (AU-3).
# Each is small because its real lanes are (N-55). `diversity_bar` caps by the space, so a generator that collapsed
# to a few questions would pass that bar; this table is what catches it.
SMALL_SPACES = {"orderings": 16, "neg_power_coeff": 33, "distinct_partitions": 40, "necklaces": 70,
                "square_of_class": 75, "cycle_colorings": 100, "pigeonhole_force": 135,
                # W-API2 (2026-11-06): 17.3 states n = 2..13 in 5 frames, 60 questions in all
                "subset_count": 60,
                "sphere_area_volume": 36,  # W-G63 2026-11-06: 64.11 draws R = 1..12 in 3 frames
                # W-VB76 (2026-11-06): the whole real space of each lane shape, seeds 1-400 (N-55): 78.11 two-entry p
                # against a 0/1 q; 79.10 Q∝x^e with e in ±1..6 (no 1) and an integer k = 2..12; 79.13 k = 2..9, mg = 5..90
                "b78_kl_finite_ff_ii": 58, "b79_power_ratio_i": 121, "b79_spring_extension_ii": 144,
                # W-VB80 (2026-11-07): BFS layers on 2 and 3 edges; the real lanes 84.11 and 84.20 write 2 and 12
                # distinct questions over seeds 1-400 (a graph on 3 or 4 vertices)
                "b84_bfs_layers_2": 8, "b84_bfs_layers_3": 78}


def test_only_the_listed_ops_have_a_small_question_space_and_none_shrinks():
    spaces = {op.name: question_space(op) for op in R.all_ops() if op.parity is not None and op.python_emitters}
    small = {n: s for n, s in spaces.items() if s < DISTINCT_FLOOR}
    assert set(small) == set(SMALL_SPACES), small
    shrunk = {n: (s, SMALL_SPACES[n]) for n, s in small.items() if s < SMALL_SPACES[n]}
    assert shrunk == {}, shrunk
