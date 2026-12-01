"""Parity of the arith and numtheory ops (Spec 03 T-306, the S3-3N share).

The same check as test_parity.py (`parity_failures`): each op's seeded
generator writes questions in the shapes its lanes use, the transcriber reads
them, every emitter is compiled, statically checked and run in pyexec, and all
emitters must print the same text, equal to the op's in-process `reference`.

`OPS_PARITY_N` inputs per op (default 60; the T-306 gate runs 1,000). The
falsification tests register a broken emitter beside the good ones, taken from
real mistakes: the op-table prototype's inclusion-exclusion that floors a
negative product (`(-1) ** (r + 1) * n // lcm`), and a CRT merge that forgets
caution C-2 (crt returns the product of moduli that share a factor).
"""
from __future__ import annotations

import os

import pytest
from test_parity import diversity_bar, parity_failures, parity_run

from olympiad_data.tool_records.ops import (  # noqa: F401  (registers the ops until compile.py imports them)
    arith,
    numtheory,
)
from olympiad_data.tool_records.ops import registry as R
from olympiad_data.tool_records.pyexec import PyExecutor

N_INPUTS = int(os.environ.get("OPS_PARITY_N", "60"))
MINE = sorted(op.name for op in R.all_ops() if op.module in {"arith", "numtheory"})


@pytest.fixture(scope="module")
def ex():
    with PyExecutor(2) as x:
        yield x


def test_the_modules_register_their_ops():
    assert len([n for n in MINE if R.lookup(n).module == "arith"]) == 34  # S3-CG: power_rule (retired by W-LIBFIRST, N-171); S3-DEC: decimal_value, to_decimal, decimal_percent_change; W-RES: decimal_eval_at, to_fraction; W-SM: decimal_abs_roots, solve_at
    assert len([n for n in MINE if R.lookup(n).module == "numtheory"]) == 51  # S3-CG: bezout_family; W-NT: is_square_residue, valuation_or_undefined, square_of_class, normalize_homogeneous; W-B3: euler_residue, two_square_pairs, zero_term_square_x/_y, blocking_prime, power_order_mod_two_power, pell_residues, pell_first_or_none, phi_tau_sigma_product, square_residue_table, square_mod_verdict


@pytest.mark.parametrize("name", MINE)
def test_every_emitter_prints_the_same_and_the_reference(ex, name):
    op = R.lookup(name)
    failures, seen, _, n_questions = parity_run(op, ex, n=N_INPUTS)
    assert failures == [], failures[:3]
    assert max(seen) == len(op.python_emitters), (seen, len(op.python_emitters))  # every emitter ran on some input
    assert n_questions >= diversity_bar(op, N_INPUTS), n_questions  # the generator varies its inputs (capped by its space)


def _with_extra_emitter(base: str, name: str, emitter: R.Emitter) -> R.Op:
    good = R.lookup(base)

    def parity(rng):
        c = R.case(good.parity(rng))
        return R.Case(c.question, name + c.op_line[len(base):], c.declare, c.wording)
    return R.Op(name, good.params, good.result_type, good.python_emitters + (emitter,), good.comparator, good.why,
                good.words, parity, good.reference, module="test")


def test_parity_catches_the_floored_inclusion_exclusion(ex):
    """The prototype wrote `(-1) ** (r + 1) * n // math.lcm(*s)`: `//` binds after the sign, so a
    negative term floors away from zero and the count is off whenever n is not a multiple of the lcm."""
    def floored(n, a, b, c):
        return R.Prog((f"d = ({a.py}, {b.py}, {c.py})",),
                      f"sum((-1) ** (r + 1) * {n.py} // math.lcm(*s) for r in range(1, len(d) + 1) "
                      "for s in itertools.combinations(d, r))")
    try:
        R.register(lambda: _with_extra_emitter("count_divisible_by_any", "count_divisible_broken",
                                               R.Emitter("floored product", floored)))
        failures, _, _ = parity_failures(R.lookup("count_divisible_broken"), ex, n=30)
        assert any("emitters disagree" in f[2] for f in failures)
    finally:
        R.unregister("count_divisible_broken")


def test_parity_catches_a_crt_merge_without_the_lcm(ex):
    """Caution C-2: crt([15, 10, 4], [0, 0, 0]) is (0, 600), the product of the moduli; the class is mod 60."""
    def product(r1, m1, r2, m2):
        return R.Prog((f"c = sympy.ntheory.modular.crt([{m1.py}, {m2.py}], [{r1.py}, {r2.py}])",),
                      "(c[0], c[1]) if c is not None else 'no solution'")
    try:
        R.register(lambda: _with_extra_emitter("crt_merge", "crt_merge_broken", R.Emitter("crt without lcm", product)))
        failures, _, _ = parity_failures(R.lookup("crt_merge_broken"), ex, n=30)
        assert any("emitters disagree" in f[2] for f in failures)
    finally:
        R.unregister("crt_merge_broken")


def test_parity_catches_a_wrong_reference(ex):
    """Falsification of the reference oracle on a one-emitter op: euclid_triple in formula order, not sorted."""
    good = R.lookup("euclid_triple")
    unsorted = R.Emitter("formula order", lambda m, n: R.Prog((), f"[{m.py} ** 2 - {n.py} ** 2, 2 * {m.py} * {n.py}, "
                                                                   f"{m.py} ** 2 + {n.py} ** 2]"))
    try:
        R.register(lambda: R.Op("euclid_triple_broken", good.params, good.result_type, (unsorted,), good.comparator,
                                good.why, good.words,
                                lambda rng: R.Case(R.case(good.parity(rng)).question, "euclid_triple_broken(n1, n2)"),
                                good.reference, module="test"))
        failures, _, _ = parity_failures(R.lookup("euclid_triple_broken"), ex, n=30)
        assert any("reference" in f[2] for f in failures)
    finally:
        R.unregister("euclid_triple_broken")
