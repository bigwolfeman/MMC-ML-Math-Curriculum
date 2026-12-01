"""T-309 (S3-PC) emitter and parity fixes: a `hole` has no `cancel` emitter (sympy cancels the shared factor when it
builds `n / d`, so `cancel` never ran); no `domain` emitter applies to a quotient with a shared factor (sympy's built
quotient has lost the removable point; the draw is a named reject, never a wrong domain); the parity generators of `geom_find_ratio`, `series_coeff` and `catalan` stay
off the inputs that turn a call into the identity (`root(x, 1)`, `diff(e, x, 0)`) and that no real lane draws; the
`pairs` formula and the `percent_change` sum emitter step aside where they would write a product with 0 (real draws
of 15.8 and 6.21.1).
"""
from __future__ import annotations

import random
import re

import pytest

from olympiad_data.tool_records import lane_spec as LS
from olympiad_data.tool_records.ops import compile as OC
from olympiad_data.tool_records.ops import registry as R
from olympiad_data.tool_records.ops import transcribe as TR
from olympiad_data.tool_records.pyexec import PyExecutor

from test_parity import parity_lane


@pytest.fixture(scope="module")
def ex():
    with PyExecutor(1) as e:
        yield e


def stdout(ex, lane, question: str) -> list:
    bodies = [c.filled.body for c in OC.fill_variants(lane, question)]
    return [r.out.strip() for r in ex.run_many(bodies)], bodies


def test_the_hole_op_has_only_the_limit_emitter(ex):
    """A real 6.17.3 question: the shared factor is written in both products."""
    q = "Determine the hole of $r(x) = (x − 99)(−x − 101)/(x − 99)(8x + 120)$?"
    lane = parity_lane(R.Case(q, "hole(m1)", declare="functions=all divisor_product=yes"))
    outs, bodies = stdout(ex, lane, q)
    assert [e.key for e in R.lookup("hole").python_emitters] == ["zero of gcd(n, d), then the limit there"]
    assert len(bodies) == 1 and "sympy.limit(" in bodies[0] and "cancel" not in bodies[0]
    assert outs == ["(99, -25/114)"]  # (-99 - 101) / (8 * 99 + 120) = -200/912


def test_a_domain_with_a_shared_factor_is_a_named_reject_and_the_reference_excludes_its_zero(ex):
    """`(-9x)/(-2x)`: sympy builds the quotient as 9/2, so `singularities` found nothing and the program printed the
    reals, and the reference printed the same (parity passed). No emitter applies now (`no_emitter`, never a wrong
    domain), and the reference, from the written denominator, excludes 0. The parity generator draws no shared factor."""
    q = "Find the domain restriction of $r(x) = (−9x)/(−2x)$?"
    case = R.Case(q, "domain(m1)", declare="functions=all")
    lane = parity_lane(case)
    with pytest.raises(OC.CompileError) as err:
        OC.fill_variants(lane, q)
    assert err.value.code == "no_emitter" and "share a factor" in err.value.detail
    atoms = TR.transcribe(q, **lane.declarations())
    args = [R.Arg(OC.atom_type(atoms.ref(r)), None, atoms.ref(r), None) for r in LS.parse_op_line(case.op_line).refs()]
    assert R.lookup("domain").reference(*args) == "Union(Interval.open(-oo, 0), Interval.open(0, oo))"
    q2 = "Find the domain restriction of $r(x) = (10x)/(x + 999)$?"  # no shared factor: both emitters, one answer
    outs2, bodies2 = stdout(ex, parity_lane(R.Case(q2, "domain(m1)", declare="functions=all")), q2)
    assert len(bodies2) == 2 and set(outs2) == {"Union(Interval.open(-oo, -999), Interval.open(-999, oo))"}, outs2
    rng = random.Random("domain|0")
    for _ in range(500):
        c = R.case(R.lookup("domain").parity(rng))
        OC.fill_variants(parity_lane(c), c.question)  # raises no_emitter on a shared factor


@pytest.mark.parametrize("op, pattern, low", [
    ("geom_find_ratio", r"a_\{(\d+)\}", 3),
    ("series_coeff", r"x\^\{(\d+)\}", 1),
    ("catalan", r"(?<![\d.])(\d+)(?![\d.])", 2),
])
def test_parity_generators_stay_off_the_identity_inputs(op, pattern, low):
    rng = random.Random(f"{op}|0")
    seen = set()
    for _ in range(500):
        c = R.case(R.lookup(op).parity(rng))
        seen.add(min(int(x.replace(",", "")) for x in re.findall(pattern, c.question)))
    assert min(seen) == low, sorted(seen)[:5]


@pytest.mark.parametrize("question, call, answer, dropped", [
    ("Interpreting pairwise meetings as edges, how many edges does the complete graph on 0 vertices have?",
     "pairs(n1)", "0", "n (n - 1) // 2"),
    ("A value 1,000 increases by 0%. Find final value $F$.", "percent_change(n1, n2)", "1000", "v + v p / 100"),
])
def test_no_emitter_writes_a_product_with_the_questions_0(ex, question, call, answer, dropped):
    """Real draws (15.8 complete_graph_edges n = 0, 6.21.1 model_percent p = 0): the emitter that would write
    `0 * (0 - 1)` or `v * 0` steps aside, the others serve and print the answer."""
    lane = parity_lane(R.Case(question, call))
    keys = {k for _body, cand in OC._variants(lane, question)[1] for k in cand.keys}
    outs, bodies = stdout(ex, lane, question)
    assert keys and not any(k.endswith(dropped) for k in keys), keys
    assert len(bodies) >= 2 and set(outs) == {answer}, (outs, bodies)
    assert all(" * 0" not in b and "(0 * " not in b for b in bodies), bodies
