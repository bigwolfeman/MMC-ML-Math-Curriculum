"""Python ops of the counting dual lanes in Lean-only bands (W-API2; maintainer ruling 6, 2026-11-06).

Ruling 6 gives Python lanes to the counting calls that the Lean-only stages teach in no record (or in fewer than 3
program shapes): `sympy.subsets` (the manifest names "how many subsets does a 5-element set have" as its host). The
17.3 tiling lane reuses `arith.tilings_1_2` (band 15), which already writes `sympy.fibonacci(n + 1)` and the domino
count sum. Each op is the Python half of a dual lane (STYLE §6.1, `lane_spec.DUAL_STAGES`; T-012: the
question ends with `Use Python.` or `Use Lean.`); the Lean half keeps its own op. A program counts the objects the
question names (STYLE §4.3); it does not run the route the 17.3 question asks the solver to choose.

| op | asks for (stage) | emitters (one program shape each) |
|---|---|---|
| `subset_count(n)` | the number of subsets of an n-element set (17.3) | the sum of `math.comb(n, k)` over k; the sum of `sympy.binomial(n, k)` over k; `len(list(sympy.subsets(range(n))))` (the one enumeration) |

W-LIBFIRST (2026-11-07): the counting calls come first, and one enumeration stays: `sympy.subsets` lists the
subsets the question's "direct counting" names, and 17.3 is its only host (ruling 6 names `sympy.subsets`). The
second enumeration, the in/out choices `itertools.product(range(2), repeat=n)`, is gone: it listed 2^n tuples where
a counting call exists.

The op has a `parity` generator inside the stage's range and frames, and a `reference` by a route no emitter takes
(N-54): the subsets as bit masks counted.
"""
from __future__ import annotations

import random

from olympiad_data.tool_records.ops.registry import Case, Emitter, NotApplicable, Op, Prog, T, register


def _op(name: str, params: tuple, result_type, emitters: tuple, comparator: str, why: str, words: tuple, parity,
        reference) -> Op:
    return Op(name=name, params=params, result_type=result_type, python_emitters=emitters, comparator=comparator,
              why=why, words=words, parity=parity, reference=reference, module="counting_b")


def _size(a, low: int) -> int:
    v = a.atom.value
    if not v.is_Integer or int(v) < low:
        raise NotApplicable(f"{a.atom.text!r} is not an integer >= {low}")
    return int(v)


# ---------------------------------------------------------------- 17.3 direct_count_subsets

def _sc_n(n) -> str:
    _size(n, 0)
    return n.py


def _sc_comb(n) -> Prog:
    m = _sc_n(n)
    return Prog((), f"sum(math.comb({m}, k) for k in range({m} + 1))")


def _sc_binomial(n) -> Prog:
    m = _sc_n(n)
    return Prog((), f"sum(sympy.binomial({m}, k) for k in range({m} + 1))")


def _sc_subsets(n) -> Prog:
    """The one enumeration (W-LIBFIRST): the library lists the subsets and the program counts them."""
    return Prog((), f"len(list(sympy.subsets(range({_sc_n(n)}))))")


def _sc_reference(n) -> str:
    m = _size(n, 0)
    return str(sum(1 for _ in range(1 << m)))


_SC_Q = ("How many subsets does a {n}-element set have? Choose direct counting or a recurrence and carry it out.",
         "Count the subsets of a {n}-element set — pick direct counting or a recurrence and execute it.",
         "A set has {n} elements. Choose the opening and report its number of subsets.",
         "Open with the right route and give the subset count of a {n}-element set.",
         "Direct count or recurrence? Carry it out and give #subsets of a {n}-element set.")


def _sc_parity(rng: random.Random) -> Case:
    """`CountingVsRecurrenceGenerator`, direct_count_subsets: n in 2..13."""
    return Case(rng.choice(_SC_Q).format(n=rng.randint(2, 13)), "subset_count(n1)")


@register
def subset_count() -> Op:
    return _op("subset_count", (("n", T("Int")),), T("Int"),
               (Emitter("sum(math.comb(n, k))", _sc_comb),
                Emitter("sum(sympy.binomial(n, k))", _sc_binomial),
                Emitter("len(list(sympy.subsets(range(n))))", _sc_subsets)),
               "int",
               "the number of `subsets` of an n-element set (17.3)",
               ("subsets",),
               _sc_parity, _sc_reference)
