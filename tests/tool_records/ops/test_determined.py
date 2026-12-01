"""An op argument is a given (L30, W-OPFIX 2026-11-07).

Contract under test:
- An emitter's `Prog.consumed` exempts notation the call assumes (the `= 0` of `sympy.solve(lhs, x)`), never the
  number of an argument the op line passes (`compile.given_numbers`). A program that drops one fails the L30
  grounding check of `emit.python_checks`, which admission, the linter (L30 on records, L84 on fills) and the
  parity test all run.
- The one way to leave an argument out is to declare its parameter `Op.determined`: a value the other arguments
  fix. Every emitter that leaves a declared parameter out refuses (`NotApplicable`) a draw where that argument
  has another value, so the declaration cannot hide a given that decides the answer (the 8.3 modulus).

Falsified on the v1 8.3 emitter (the gcd at the representative n = r, the modulus consumed): undeclared, it fails
L30; declared `determined`, it fails the refusal check.
"""
from __future__ import annotations

import dataclasses
import os
import random

import pytest

from olympiad_data.tool_records import emit as E
from olympiad_data.tool_records import lane_spec as LS
from olympiad_data.tool_records.ops import compile as OC
from olympiad_data.tool_records.ops import numtheory as NT
from olympiad_data.tool_records.ops import registry as R
from olympiad_data.tool_records.ops import transcribe as TR

from op_draws import op_lane

N_INPUTS = int(os.environ.get("OPS_PARITY_N", "60"))
DELTAS = (1, 2, 3)  # +2 keeps a parity (an even leg stays even), so a parity-only guard is not enough


def _args(c: R.Case) -> tuple:
    """(lane, the op line's top-level argument list) of a parity case, resolved the way the compiler does."""
    lines = [f"declare: {c.declare}"] if c.declare else []
    lines += [f"wording: {c.wording}"] if c.wording else []
    lane = op_lane("x.1", "determined", *lines, f"op: {c.op_line}")
    line = OC._selected(lane, c.question)
    atoms = OC.atoms_of(lane, c.question)
    ctx = OC._Ctx(atoms, OC.structure_names(c.question, atoms))
    kind, name, nodes = line.call
    assert kind == "call" and all(n[0] == "ref" for n in nodes), line.text
    fresh = OC._fresh_args(R.lookup(name), ctx)  # the lane-declared letters an op takes after its arguments (`k`)
    return lane, [OC._ref_arg(n[1], ctx) for n in nodes], list(fresh)


def _moved(arg: R.Arg, delta: int) -> R.Arg:
    atom = arg.atom
    v = str(int(atom.merged) + delta)
    new = dataclasses.replace(atom, text=v, merged=v)
    return R.Arg(arg.type, new.python(), new, arg.name)


def determined_failures(op: R.Op, n: int = N_INPUTS) -> tuple:
    """(failures, {param: times an emitter left it out}) over n parity cases of `op`."""
    rng = random.Random(f"{op.name}|determined")
    declared = {p for p, _ in op.determined}
    index = {p: i for i, (p, _) in enumerate(op.params)}
    used = dict.fromkeys(declared, 0)
    failures = []
    for _ in range(n):
        c = R.case(op.parity(rng))
        _, args, fresh = _args(c)
        for em in op.python_emitters:
            try:
                prog = em.build(*args, *fresh)
            except R.NotApplicable:
                continue
            for p in declared:
                a = args[index[p]]
                if not isinstance(a.atom, TR.Number) or a.atom.merged not in prog.consumed:
                    continue
                used[p] += 1
                for d in DELTAS:
                    moved = list(args)
                    moved[index[p]] = _moved(a, d)
                    try:
                        em.build(*moved, *fresh)
                    except R.NotApplicable:
                        continue
                    failures.append((c.question, em.key, p, d))
    return failures, used


@pytest.mark.parametrize("name", sorted(op.name for op in R.all_ops() if op.determined))
def test_a_determined_parameter_is_fixed_by_the_other_arguments(name):
    op = R.lookup(name)
    failures, used = determined_failures(op)
    assert failures == [], f"{name}: an emitter leaves out a parameter it does not check: {failures[:3]}"
    assert all(used.values()), f"{name}: a declared parameter no emitter leaves out (a stale declaration): {used}"


def _v1_gcd_class(lib: str):
    """The v1 8.3 emitter: the gcd at the representative n = r, the modulus m consumed."""
    def build(a, b, r, m) -> R.Prog:
        NT._modulus(m)
        return R.Prog((), R.expr(f"{lib}({R.plus(r.py, a.py)}, {R.plus(r.py, b.py)})"), consumed=(m.atom.merged,))
    return build


def _v1_op(name: str, determined: tuple = ()) -> R.Op:
    good = R.lookup("gcd_on_class")

    def parity(rng):
        c = R.case(good.parity(rng))
        return R.Case(c.question, name + c.op_line[len("gcd_on_class"):])
    return R.Op(name, good.params, good.result_type, (R.Emitter("v1 representative", _v1_gcd_class("math.gcd")),),
                good.comparator, good.why, good.words, parity, good.reference, determined=determined)


Q83 = "Find the fixed gcd of $n+96$ and $n+99$ when $n \\equiv 1 \\pmod{3}$."


def test_the_period_form_writes_every_given():
    lane = op_lane("8.3", "controlled_gap_gcd", "op: gcd_on_class(n1, n2, n3, n4)")
    for comp in OC.fill_variants(lane, Q83):
        assert "range(1, 3 * (99 - 96), 3)" in comp.filled.body and comp.consumed == frozenset()
        E.python_checks(comp.filled, Q83, lane.wording() | set(comp.consumed))


def test_falsify_an_undeclared_dropped_argument_fails_l30():
    """The v1 8.3 program (`math.gcd(1 + 96, 1 + 99)`): its emitter consumed the modulus 3. The compiler no longer
    counts that, so the L30 grounding check names the dropped 3."""
    try:
        R.register(lambda: _v1_op("gcd_on_class_v1"))
        lane = op_lane("8.3", "controlled_gap_gcd", "op: gcd_on_class_v1(n1, n2, n3, n4)")
        (comp,) = OC.fill_variants(lane, Q83)
        assert comp.filled.body == "import math\nprint(math.gcd(1 + 96, 1 + 99))"
        assert comp.consumed == frozenset()
        with pytest.raises(E.EmitError) as exc:
            E.python_checks(comp.filled, Q83, lane.wording() | set(comp.consumed))
        assert "3" in exc.value.detail
    finally:
        R.unregister("gcd_on_class_v1")


def test_falsify_declaring_the_modulus_determined_fails_the_refusal_check():
    """The same v1 emitter with `m` declared determined passes L30, and the refusal check names it: the emitter
    builds a program for every other modulus, so the modulus is not fixed by a, b and r."""
    try:
        R.register(lambda: _v1_op("gcd_on_class_v1d", (("m", "claimed: m = b - a in every draw"),)))
        failures, used = determined_failures(R.lookup("gcd_on_class_v1d"), n=20)
        assert used["m"] == 20 and len(failures) == 20 * len(DELTAS)
    finally:
        R.unregister("gcd_on_class_v1d")


def test_falsify_a_class_whose_gcd_is_not_fixed_fails_parity_on_the_v1_verdict():
    """The verdict parity draws classes whose gcd is not fixed (`_split_gcd_instance`): the claim holds at n = r and
    fails on the class, so the v1 verdict (the representative alone) disagrees with the reference."""
    rng = random.Random("split")
    for _ in range(20):
        a, b, r, m, g = NT._split_gcd_instance(rng)
        values = {NT.math.gcd(n + a, n + b) for n in range(r, m * (b - a), m)}
        assert NT.math.gcd(r + a, r + b) == g and values != {g}


def test_register_refuses_a_determined_entry_that_is_not_a_parameter():
    good = R.lookup("gcd_on_class")
    with pytest.raises(ValueError, match="determined"):
        R.register(lambda: dataclasses.replace(good, name="gcd_on_class_bad", determined=(("q", "no such param"),)))
    with pytest.raises(ValueError, match="determined"):
        R.register(lambda: dataclasses.replace(good, name="gcd_on_class_bad2", determined=(("m", " "),)))
    assert "gcd_on_class_bad" not in {op.name for op in R.all_ops()}


def test_given_numbers_skips_determined_and_span_arguments():
    op = R.lookup("arith_series")
    q = "Compute $S_{5}$ from $3 + 7 + ... + 19$."
    c = R.Case(q, "arith_series(n1, n2, n3, n4)", declare="letters=k")
    _, args, _ = _args(c)
    assert OC.given_numbers(op, args) == {"3", "7"}  # n and an are declared determined; a1 and a2 are givens
    assert OC.given_numbers(R.lookup("gcd_on_class"), _args(R.Case(Q83, "gcd_on_class(n1, n2, n3, n4)"))[1]) == {
        "96", "99", "1", "3"}
    assert LS  # the lane parser is the one the compiler uses (imported for op_lane)
