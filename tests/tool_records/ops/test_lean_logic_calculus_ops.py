"""Spec 03 T-703 (W-C36): the Lean op lanes of 34.13-34.21 and 36.1-36.13, and the ops of `ops/lean_logic.py`
and `ops/lean_calculus.py`.

`fixtures/lean_logic_calculus_pins.json` pins one real draw per `op:` line of `band-34-logic/proof-verbs.md` and
`band-36-calculus/calculus-foundations.md` (per lane of a block that two lanes share): the first draw of seeds 1-400
that the lane admits and that selects the line. Each pin holds the question, the guess, the record body, the
theorems checked beside `t` and the answer marks (`ignored/spec03/w-c36/tools/mkpins.py` writes the file). The
AFTER admission kernel-checked every admitted body on the 3070.

The other tests pin what the ops compute. Each op refuses a guess that is not its value, and refuses references
that are not an instance of the object its proof assumes, before it writes a statement. Each op's value is
compared with an oracle that takes another route, over 1,000 seeded instances drawn from the generator's ranges
(a brute force over residues, an interpolation, an additive order, the recurrence itself, `sympy.multiplicity`,
every graph on five vertices, `sympy.limit`, a linear search).
"""
from __future__ import annotations

import itertools
import json
import random
import re
from fractions import Fraction
from pathlib import Path

import pytest
import sympy

from olympiad_data.tool_records import emit as E
from olympiad_data.tool_records import family as F
from olympiad_data.tool_records import lane_spec as LS
from olympiad_data.tool_records.ops import lean as LL
from olympiad_data.tool_records.ops import lean_calculus as LC
from olympiad_data.tool_records.ops import lean_logic as LG
from olympiad_data.tool_records.ops import transcribe as T

PINS = json.loads((Path(__file__).parent / "fixtures" / "lean_logic_calculus_pins.json").read_text())
FILES = ["band-34-logic/proof-verbs.md", "band-36-calculus/calculus-foundations.md"]
STAGES = {f"34.{i}" for i in range(13, 22)} | {f"36.{i}" for i in range(1, 14)}
N = 1000
OWN_OPS = sorted(n for n, o in LL.LEAN_OPS.items() if o.build.__module__ in (LG.__name__, LC.__name__))


@pytest.fixture(scope="module")
def fam():
    return F.load_family([F.TRACES / f for f in FILES])


def _lane(fam, stage, lane):
    block = fam.blocks[(stage, lane)]["lean"]
    assert block.is_op_lane, f"{stage} {lane} is not an op lane"
    return block


def _emit(fam, pin, guess=None):
    lane = _lane(fam, pin["stage"], pin["lane"])
    return lane, E.emit(lane, pin["question"], pin["guess"] if guess is None else guess,
                        LS.DrawKey(pin["stage"], pin["lane"], pin["seed"]))


def _id(p):
    return f"{p['stage']}-{p['lane']}-s{p['seed']}"


# ---------------------------------------------------------------- pins

@pytest.mark.parametrize("pin", PINS, ids=[_id(p) for p in PINS])
def test_every_op_line_writes_its_pinned_record(fam, pin):
    lane, em = _emit(fam, pin)
    assert lane.op_lines[em.filled.bind_index].text == pin["op_line"]
    assert (em.kind, em.outcome) == (pin["kind"], pin["outcome"])
    assert em.body == pin["body"]
    extra, names = E.check_theorems(lane, em)
    assert (extra, list(names)) == (pin["checks"], pin["names"])
    marks = LL.answer_marks(lane, em, pin["question"])
    assert (marks.rule, [em.body[a:b] for a, b in marks.spans]) == (pin["rule"], pin["spans"])


def test_the_pins_cover_every_op_line_and_every_record_lane(fam):
    # Lean blocks and rows only: the Python lanes of 36.3, 36.4, 36.8 and 36.13 (W-READ) are pinned by
    # test_calculus_ops.py, which admits every real draw of each.
    lines = {(lane.header["stage"], lane.header["lane"], o.text) for by in fam.blocks.values() for lane in by.values()
             if lane.header["stage"] in STAGES and lane.is_op_lane and lane.get("tool") == "lean" for o in lane.op_lines}
    pinned = {(p["stage"], _lane(fam, p["stage"], p["lane"]).header["lane"], p["op_line"]) for p in PINS}
    assert pinned == lines
    records = {k for k, by in fam.coverage_rows.items()
               if k[0] in STAGES and any(r.status == "record" and r.tool == "lean" for r in by.values())}
    assert records == {(p["stage"], p["lane"]) for p in PINS}
    assert len(records) == 18  # W-C36 12, W-READ 36.1, 36.7, 36.9 (two lanes each)


def test_the_new_ops_are_the_ones_the_lanes_name(fam):
    named = {re.match(r"(?:.*=>\s*)?(\w+)\(", o.text).group(1) for by in fam.blocks.values() for lane in by.values()
             if lane.header["stage"] in STAGES and lane.get("tool") == "lean" for o in lane.op_lines}
    assert set(OWN_OPS) <= named
    assert named - set(OWN_OPS) == {"square_residue_obstruction"}  # 34.19 reuses the 18.6 op


def test_every_pin_is_a_bare_tactic_proof_with_no_sorry():
    for p in PINS:
        assert "sorry" not in p["body"] and "sorry" not in p["checks"], _id(p)
        assert p["body"].startswith("import Mathlib\ntheorem t "), _id(p)


# ---------------------------------------------------------------- refusals of a wrong guess

def _wrong(guess: str) -> str:
    """The guess with its last integer raised by one (`{1,3}` -> `{1,4}`, `ord=3;gcd=7` -> `ord=3;gcd=8`,
    `3n²+21n+3` -> `3n²+21n+4`, `-1` -> `0`)."""
    m = list(re.finditer(r"[-−]?\d+", guess))[-1]
    v = int(m.group().replace("−", "-")) + 1
    return guess[:m.start()] + str(v) + guess[m.end():]


@pytest.mark.parametrize("pin", PINS, ids=[_id(p) for p in PINS])
def test_a_value_op_refuses_a_guess_that_is_not_its_value(fam, pin):
    with pytest.raises(E.EmitError) as exc:
        _emit(fam, pin, guess=_wrong(pin["guess"]))
    assert exc.value.code == "value_disagrees", exc.value.detail


# ---------------------------------------------------------------- refusals of a non-instance

@pytest.mark.parametrize("stage, lane, question, guess, match", [
    # 34.13: one case per residue, so the modulus is small
    ("34.13", "forall_residue_image", "Take $n$ to be an arbitrary integer and consider it mod $13$. For "
     "$P(n)=1*n^2+3*n+1$, report every possible value of $P(n)\\bmod 13$, true for all integers $n$.", "{1}",
     "outside 2..12"),
    # 34.14: the hole template is a quadratic, so P is a cubic
    ("34.14", "forall_forward_difference", "Fix an arbitrary integer $n$ and expand. For $P(n)=1*n^2+9*n-1$, give "
     "the forward difference $P(n+1)-P(n)$ as an expanded polynomial in $n$.", "0n²+2n+10", "degree 3"),
    # 34.15: an order and an exponent are positive
    ("34.15", "forall_order_of_power", "Fix an arbitrary group $G$ and an arbitrary $g\\in G$ with "
     "$\\operatorname{ord}(g)=0$. By reducing the divisibility condition, report $\\operatorname{ord}(g^{14})$ and "
     "the $\\gcd$ used.", "ord=0;gcd=14", "not both positive"),
    # 34.16: the numbers are those of S(1)=a, S(k+1)=S(k)+(a+d*k), C(n)=a*n+d*n*(n-1)/2
    ("34.16", "induction_weak_closed_form", "$S(1)=4$, $S(k+1)=S(k)+(5+2*k)$ for $k\\ge1$, and "
     "$C(n)=4*n+2*n*(n-1)/2$. Certify $C=S$ by weak induction and report $S(10)$.", "130", "are not S"),
    # 34.17: the split coefficient is 2a
    ("34.17", "induction_strong_split_recurrence", "Given $T(1)=3$ and $T(m)=T(j)+T(m-j)+5*j*(m-j)$ for every "
     "$1\\le j<m$: certify $C(n)=3*n^2$ by strong induction, evaluate $T(6)$.", "108", "the split coefficient"),
    # 34.20: an even valuation refutes no square
    ("34.20", "contradiction_valuation_parity", "Route: contradiction via $3$-adic valuation parity. Show $N=18$ is "
     "not a perfect square; report $v_{3}(N)$.", "2", "is even"),
    ("34.20", "contradiction_valuation_parity", "Route: contradiction via $4$-adic valuation parity. Show $N=8$ is "
     "not a perfect square; report $v_{4}(N)$.", "1", "not a prime"),
    # 34.21: a sequence that meets the bound at k = 2 is no instance
    ("34.21", "contradiction_erdos_gallai", "Route: contradiction via the Erdos-Gallai bound at $k=2$. Show no "
     "simple graph has degree sequence $[2,2,2,1,1]$; report the deficit $L-R$ at $k=2$.", "0", "meets the"),
    ("34.21", "contradiction_erdos_gallai", "Route: contradiction via the Erdos-Gallai bound at $k=3$. Show no "
     "simple graph has degree sequence $[4,4,4,0,0]$; report the deficit $L-R$ at $k=3$.", "1", "at k = 2"),
    # 36.2: the numerator has the root a
    ("36.2", "stage36_limit_simplification", "Evaluate the limit by factoring and cancelling. Data: "
     "lim_{x→2} (x^2−8x+13)/(x−2).", "-4", "root a"),
    # 36.10: the threshold is in (0, 1)
    ("36.10", "stage36_sequence_bounds", "Find the least n with a_n>c. Data: a_n=n/(n+1), c=7/7.", "1",
     "threshold in"),
], ids=["residue_modulus", "fd_not_cubic", "order_zero", "weak_numbers", "strong_coefficient", "valuation_even",
        "valuation_not_prime", "eg_graphic", "eg_k3", "limit_no_root", "threshold_one"])
def test_an_op_refuses_references_that_are_not_an_instance(fam, stage, lane, question, guess, match):
    with pytest.raises(E.EmitError, match=match) as exc:
        E.emit(_lane(fam, stage, lane), question, guess, LS.DrawKey(stage, lane, 0))
    assert exc.value.code == "op_arg_type"


def test_a_question_in_another_data_shape_selects_no_op_line(fam):
    """36.2's op assumes the shape `(x^2−bx+c)/(x−a)`; a question written `x^2+bx` is not compiled at all."""
    lane = _lane(fam, "36.2", "stage36_limit_simplification")
    question = "Evaluate the limit by factoring and cancelling. Data: lim_{x→2} (x^2+-8x+12)/(x−2)."
    assert LS.select_op(lane, question) is None
    with pytest.raises(E.EmitError) as exc:
        E.emit(lane, question, "-4", LS.DrawKey("36.2", "stage36_limit_simplification", 0))
    assert exc.value.code != "value_disagrees"


def test_the_template_without_a_question_core_is_excluded(fam):
    from olympiad_data.tool_records import admission as AD

    class _D:
        question, answer = "Compute this sequences and Convergence Intuition. Values: a_n=n/(n+1), c=7/10.", "3"

    assert AD.predicate_hit(_lane(fam, "36.10", "stage36_sequence_bounds"), _D()) == "template_excluded"
    _D.question = "Find the least n with a_n>c. Data: a_n=n/(n+1), c=7/10."
    assert AD.predicate_hit(_lane(fam, "36.10", "stage36_sequence_bounds"), _D()) is None


# ---------------------------------------------------------------- oracles by another route

def _build(op, question, refs, holes, declare=None):
    atoms = T.transcribe(question, **(declare or {}))
    return LL.LEAN_OPS[op].build([atoms.ref(r) for r in refs], [LL.Lit(h) for h in holes])


def _accepts_only(op, question, refs, holes, wrong, declare=None):
    """The op builds with the oracle's holes and refuses the same holes with one changed."""
    _build(op, question, refs, holes, declare)
    with pytest.raises(LL.LeanOpError) as exc:
        _build(op, question, refs, wrong, declare)
    assert exc.value.code == "value_disagrees"


def test_poly_residue_image_agrees_with_a_brute_force_over_integers():
    rng = random.Random(3413)
    for _ in range(N):
        m, a, b, c = rng.randint(4, 6), rng.randint(1, 4), rng.randint(1, 6), rng.randint(0, 9)
        poly = f"{a}*n^2+{b}*n" + (f"+{c}" if c else "")
        q = (f"Take $n$ to be an arbitrary integer and consider it mod ${m}$. For $P(n)={poly}$, report every possible "
             f"value of $P(n)\\bmod {m}$, true for all integers $n$.")
        image = {(a * n * n + b * n + c) % m for n in range(-3 * m, 3 * m)}  # Python's % is the Lean ℤ `%` for m > 0
        wrong = image ^ {next(r for r in range(m) if r not in image)} if len(image) < m else image - {0}
        _accepts_only("poly_residue_image", q, ["m3", "n1"], [LS.lean_literal(image, "Set ℤ")],
                      [LS.lean_literal(wrong, "Set ℤ")], {"functions": "P"})


def test_forward_difference_agrees_with_an_interpolation():
    rng = random.Random(3414)
    x = sympy.Symbol("x")
    for _ in range(N):
        p3, p2, p1, p0 = rng.randint(1, 3), rng.randint(-9, 9), rng.randint(-9, 9), rng.randint(-9, 9)
        terms = [f"{p3}*n^3"] + [f"{'+' if c > 0 else '-'}{abs(c)}*n{s}" for c, s in ((p2, "^2"), (p1, "")) if c]
        poly = "".join(terms) + (f"{'+' if p0 > 0 else '-'}{abs(p0)}" if p0 else "")
        q = f"For an arbitrary fixed integer $n$, compute and expand the forward difference of $P(n)={poly}$."

        def P(n):
            return p3 * n ** 3 + p2 * n ** 2 + p1 * n + p0

        quad = sympy.Poly(sympy.interpolate([(k, P(k + 1) - P(k)) for k in range(3)], x), x)
        coeffs = [int(quad.coeff_monomial(x ** k)) for k in (2, 1, 0)]
        holes = [str(v) for v in coeffs]
        _accepts_only("forward_difference", q, ["m2"], holes, holes[:2] + [str(coeffs[2] + 1)], {"functions": "P"})


def test_order_of_power_agrees_with_the_additive_order_in_zmod():
    rng = random.Random(3415)
    for _ in range(N):
        k = rng.randint(2, 30)
        d = rng.randint(1, 40)
        order = next(t for t in range(1, k + 1) if t * d % k == 0)
        g, h = k, d
        while h:
            g, h = h, g % h
        q = (f"Fix an arbitrary group $G$ and an arbitrary $g\\in G$ with $\\operatorname{{ord}}(g)={k}$. By reducing "
             f"the divisibility condition, report $\\operatorname{{ord}}(g^{{{d}}})$ and the $\\gcd$ used.")
        _accepts_only("order_of_power", q, ["n1", "n2"], [str(order), str(g)], [str(order), str(g + 1)])


def test_weak_induction_agrees_with_the_recurrence():
    rng = random.Random(3416)
    for _ in range(N):
        a, d, big = rng.randint(2, 9), rng.randint(1, 9), rng.randint(6, 14)
        s = a
        for k in range(1, big):
            s += a + d * k
        q = (f"$S(1)={a}$, $S(k+1)=S(k)+({a}+{d}*k)$ for $k\\ge1$, and $C(n)={a}*n+{d}*n*(n-1)/2$. Certify $C=S$ by "
             f"weak induction and report $S({big})$.")
        _accepts_only("weak_induction_closed_form", q, [f"n{i}" for i in range(1, 12)], [str(s)], [str(s + 1)])


def test_strong_induction_agrees_with_the_recurrence_at_every_split():
    rng = random.Random(3417)
    for _ in range(N):
        a, big = rng.randint(2, 6), rng.randint(6, 9)
        t = {1: a}
        for m in range(2, big + 1):
            values = {t[j] + t[m - j] + 2 * a * j * (m - j) for j in range(1, m)}
            assert len(values) == 1  # the recurrence is consistent: every split j gives one value
            t[m] = values.pop()
        q = (f"Given $T(1)={a}$ and $T(m)=T(j)+T(m-j)+{2 * a}*j*(m-j)$ for every $1\\le j<m$: certify $C(n)={a}*n^2$ by "
             f"strong induction, evaluate $T({big})$.")
        _accepts_only("strong_induction_split", q, [f"n{i}" for i in range(1, 8)], [str(t[big])], [str(t[big] + 1)])


def test_strong_induction_keeps_the_question_order_of_the_hypotheses():
    q = ("$T(m)=T(j)+T(m-j)+12*j*(m-j)$ for every $1\\le j<m$, $T(1)=6$. Prove $C(n)=6*n^2$ by strong induction over "
         "all $j\\le k$, find $T(8)$.")
    built = _build("strong_induction_split", q, ["n3", "n4", "n1", "n2", "n5", "n6", "n7"], ["384"])
    sig = built.statement.signature
    assert sig.index("(h1 : ∀ m j") < sig.index("(h2 : T 1 = 6)")
    assert any(ln.strip() == "· norm_num [← h6, h2]" for ln in built.proof)
    assert any(ln.strip().startswith("rw [h1 (k + 1) 1 (le_refl 1) h6, h2,") for ln in built.proof)


def test_valuation_parity_agrees_with_sympy_multiplicity():
    rng = random.Random(3420)
    checked = 0
    while checked < N:
        p, v = rng.choice([2, 3, 5, 7]), rng.choice([1, 3, 5, 7, 9])
        m = rng.randint(1, max(2, 2_000_000 // p ** v))
        if m % p == 0:
            continue
        checked += 1
        n = p ** v * m
        q = f"Route: contradiction via ${p}$-adic valuation parity. Show $N={n}$ is not a perfect square; report $v_{{{p}}}(N)$."
        want = sympy.multiplicity(p, n)
        assert sympy.sqrt(n).is_Integer is False
        _accepts_only("valuation_parity_nonsquare", q, ["n1", "n2"], [str(want)], [str(want + 1)])


_ALL_DEGREES = {tuple(sum(1 for e in edges if i in e) for i in range(5))
                for r in range(11) for edges in itertools.combinations(itertools.combinations(range(5), 2), r)}


def test_erdos_gallai_deficit_agrees_with_every_graph_on_five_vertices():
    rng = random.Random(3421)
    checked = 0
    while checked < N:
        degs = [rng.randint(0, 4) for _ in range(5)]
        top = sorted(degs, reverse=True)
        deficit = top[0] + top[1] - (2 + sum(min(x, 2) for x in top[2:]))
        if deficit <= 0:
            continue
        assert tuple(degs) not in _ALL_DEGREES  # the claim the kernel proves: no graph on five vertices has them
        q = (f"Route: contradiction via the Erdos-Gallai bound at $k=2$. Show no simple graph has degree sequence "
             f"$[{','.join(map(str, degs))}]$; report the deficit $L-R$ at $k=2$.")
        _accepts_only("erdos_gallai_deficit", q, [f"n{i}" for i in range(1, 7)], [str(deficit)], [str(deficit + 1)])
        checked += 1


def test_limit_by_cancellation_agrees_with_sympy_limit():
    rng = random.Random(362)
    x = sympy.Symbol("x")
    for _ in range(N):
        a, r = rng.randint(-6, 6), rng.randint(-6, 6)
        b, c = a + r, a * r
        q = f"Evaluate the limit by factoring and cancelling. Data: lim_{{x→{a}}} (x^2−{b}x+{c})/(x−{a})."
        want = sympy.limit((x ** 2 - b * x + c) / (x - a), x, a)
        _accepts_only("limit_by_cancellation", q, [f"n{i}" for i in range(1, 6)], [str(want)], [str(want + 1)])


def test_least_index_above_agrees_with_a_linear_search():
    rng = random.Random(3610)
    for _ in range(N):
        q_, s = rng.randint(2, 12), rng.randint(1, 3)
        p = rng.randint(1, q_ - 1)
        least = next(n for n in range(0, 1000) if Fraction(n, n + s) > Fraction(p, q_))
        q = f"Find the least n with a_n>c. Data: a_n=n/(n+{s}), c={p}/{q_}."
        _accepts_only("least_index_above", q, ["n1", "n2", "n3"], [str(least)], [str(least + 1)])


def test_least_index_above_writes_one_case_without_a_combinator():
    """Lean's linter warns on a `<;>` that runs on one goal; the record's response must be empty."""
    one = _build("least_index_above", "Find the least n with a_n>c. Data: a_n=n/(n+1), c=1/3.", ["n1", "n2", "n3"], ["1"])
    assert one.proof[1:] == ("interval_cases n", "norm_num at h1")
    two = _build("least_index_above", "Find the least n with a_n>c. Data: a_n=n/(n+1), c=1/2.", ["n1", "n2", "n3"], ["2"])
    assert two.proof[1:] == ("interval_cases n <;> norm_num at h1",)


@pytest.mark.parametrize("poly, m, lemmas", [
    ("4*n^2+4*n+1", 4, None),            # every term vanishes mod 4: no case split
    ("4*n^2+1*n", 4, "pow_succ, Int.add_emod, h3"),  # only `1 * n` is left: no `Int.mul_emod`
    ("4*n^2+2*n+1", 4, "pow_succ, Int.add_emod, Int.mul_emod, h3"),
    ("1*n^2+3*n+1", 4, "pow_succ, Int.add_emod, Int.mul_emod, h3"),
])
def test_poly_residue_image_passes_only_the_simp_lemmas_the_instance_uses(poly, m, lemmas):
    q = (f"Take $n$ to be an arbitrary integer and consider it mod ${m}$. For $P(n)={poly}$, report every possible "
         f"value of $P(n)\\bmod {m}$, true for all integers $n$.")
    a, b, c = (int(t) for t in re.fullmatch(r"(\d+)\*n\^2\+(\d+)\*n(?:\+(\d+))?", poly).groups(default="0"))
    image = {(a * n * n + b * n + c) % m for n in range(m)}
    built = _build("poly_residue_image", q, ["m3", "n1"], [LS.lean_literal(image, "Set ℤ")], {"functions": "P"})
    forward = [ln for ln in built.proof if "simp" in ln and "rintro" not in ln]
    if lemmas is None:
        assert forward == ["  simp [Int.add_emod]"] and not any("interval_cases" in ln for ln in built.proof)
    else:
        assert forward == [f"  interval_cases h3 : n % {m} <;> simp [{lemmas}]"]
