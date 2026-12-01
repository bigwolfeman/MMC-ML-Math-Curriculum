"""W-VB80: the Lean op lanes of the band 80-84 sibling stages and the ops of `ops/lean_breadth_c.py`.

The AFTER admission kernel-checks every admitted body on the 3070. This file pins, without the kernel:

- on every draw of seeds 1-400, each lane builds the record of the DSL guess, and the generator's answer equals the
  answer an oracle computes by another route: the oracle reads the generator's instance data (`cert_payload`,
  never the question) and computes with sympy or `Fraction`, not with the op's parse;
- each value op refuses a guess that is not its value (`value_disagrees`), and each verdict op refuses the other
  outcome of its lane (`verdict_disagrees`);
- each op refuses an instance its statement does not describe (`op_arg_type`) before it writes a statement;
- the statements write the question's own object (the measure in place, the table read once in place, the identity
  permutation as the numeral 1);
- `fixtures/lean_breadth_c_pins.json` pins one real draw per (op line, outcome): its body, the theorems checked beside
  it and its weighted spans, byte for byte (`ignored/spec03/w-vb80/tools/mkpins.py` writes it; the AFTER admission
  kernel-checked every pinned body).
"""
from __future__ import annotations

import base64
import json
import re
from fractions import Fraction
from pathlib import Path

import pytest
import sympy
from sympy.combinatorics import Permutation

from olympiad_data.tool_records import emit as E
from olympiad_data.tool_records import family as F
from olympiad_data.tool_records import lane_spec as LS
from olympiad_data.tool_records.ops import lean as LL
from olympiad_data.tool_records.ops import transcribe as T

FILE = "band-80-84-breadth/verified-goal-80-84.md"
STAGES = ("80.10", "81.9", "81.16", "83.12", "84.13", "84.15", "84.16", "84.17")
PINS = json.loads((Path(__file__).parent / "fixtures" / "lean_breadth_c_pins.json").read_text())
MINE = sorted(n for n, o in LL.LEAN_OPS.items() if o.build.__module__.endswith("lean_breadth_c"))


@pytest.fixture(scope="module")
def fam():
    return F.load_family([F.TRACES / FILE])


@pytest.fixture(scope="module")
def drawer():
    from olympiad_data.tool_records.draw import Drawer

    return Drawer(1.0)


def _lane(stage):
    return f"verified_goal_sibling_{stage.replace('.', '_')}"


def _emit(fam, stage, seed, question, guess):
    block = fam.blocks[(stage, _lane(stage))]["lean"]
    assert block.is_op_lane
    return E.emit(block, question, guess, LS.DrawKey(stage, _lane(stage), seed))


def _checks(drawer, stage, seed) -> list:
    """The generator's check records (`cert_payload`, base64 JSON), drawn as the training path draws."""
    from olympiad_data.datasets.sample_draw import draw_sample

    problem, _ = draw_sample(drawer.generator(stage, 0), drawer._spin, stage=stage, difficulty=1.0, sample_seed=seed)
    payload = problem.cert_payload
    assert payload.startswith("b64:"), payload
    return json.loads(base64.b64decode(payload[4:]))["checks"]


def _op(checks, name) -> dict:
    return next(c for c in checks if c["op"] == name)


def _q(pair) -> sympy.Rational:
    return sympy.Rational(pair[0], pair[1])


def _num(v) -> str:
    v = sympy.Rational(v)
    return (str(v.p) if v.q == 1 else f"{v.p}/{v.q}").replace("-", "−")


def _oracle(stage: str, checks: list) -> str:
    """The DSL answer from the instance data, by another route than the op."""
    if stage == "80.10":  # the integral as a sympy dot product of the mass vector and f's vector
        d = _op(checks, "simple_integral")
        mu = sympy.Matrix([_q(m) for _, m in d["atoms_mu"]])
        f = sympy.Matrix([_q(dict(d["f_table"])[a]) for a, _ in d["atoms_mu"]])
        return _num(mu.dot(f))
    if stage == "81.9":  # the axioms over every ordered triple of the full table, by sympy's Matrix symmetry
        d = _op(checks, "metric_axioms_table")
        k = len(d["points"])
        m = sympy.zeros(k, k)
        for i, j, v in d["d"]:
            m[i, j] = m[j, i] = _q(v)
        ok = m.is_symmetric() and all(m[i, j] > 0 for i in range(k) for j in range(k) if i != j) and all(
            m[i, j] <= m[i, l] + m[l, j] for i in range(k) for j in range(k) for l in range(k))
        return "metric" if ok else "not_metric"
    if stage == "81.16":  # sympy's interval around the centre: the points whose distance lies in it
        d = _op(checks, "ball_membership")
        r = _q(d["radius"])
        iv = sympy.Interval(0, r, right_open=d["open"])
        dist = {(i, j): _q(v) for i, j, v in d["d"]}
        at = lambda j: 0 if j == d["center"] else dist[tuple(sorted((d["center"], j)))]  # noqa: E731
        return f"|B|={sum(1 for j in d['points'] if iv.contains(at(j)))}"
    if stage == "83.12":  # sympy's minimum of x² on the real interval, at an integer point here
        d = _op(checks, "bounded_square_min")
        x = sympy.Symbol("x")
        return f"min={_num(sympy.minimum(x ** 2, x, sympy.Interval(d['lo'], d['hi'])))}"
    if stage == "84.13":  # sympy's permutation group: (g∘f)⁻¹ against g⁻¹∘f⁻¹
        d = checks[0]
        f = Permutation([v for _, v in sorted(d["f"])])
        g = Permutation([v for _, v in sorted(d["g"])])
        # sympy composes left to right: (f * g)(x) = g(f(x)), so g∘f is f * g and g⁻¹∘f⁻¹ is f⁻¹ * g⁻¹
        return "inverse_reversal_holds" if (f * g) ** -1 == (f ** -1) * (g ** -1) else "inverse_reversal_violated"
    if stage == "84.15":  # sympy's residues: the set of e-th powers mod m
        d = _op(checks, "exhaustive_residue_cases")
        e = {"square": 2, "cube": 3, "fourth_power": 4}[d["expr"]]
        r = sympy.Symbol("r")
        values = {int(sympy.Mod(r ** e, d["modulus"]).subs(r, v)) for v in d["residues"]}
        return "attained" if d["target"] in values else "no_solution"
    if stage == "84.16":  # sympy's mod_inverse
        d = _op(checks, "ext_euclid_witness")
        return f"inv={sympy.mod_inverse(d['a'], d['m'])}"
    if stage == "84.17":  # the square mod 8 by n mod 4: odd → 1, 2 → 4, 0 → 0
        n = _op(checks, "square")["value"]
        return str({0: 0, 2: 4}.get(n % 4, 1))
    raise KeyError(stage)


@pytest.mark.parametrize("stage", STAGES)
def test_every_draw_builds_the_record_of_the_oracle_answer(drawer, fam, stage):
    for seed in range(1, 401):
        dr = drawer.draw_lane(stage, _lane(stage), seed)
        assert dr is not None, (stage, seed)
        want = _oracle(stage, _checks(drawer, stage, seed))
        assert want == dr.answer, (stage, seed, dr.question, want, dr.answer)
        built = _emit(fam, stage, seed, dr.question, E.guess_of(dr.answer))
        assert built.body.startswith("import Mathlib\ntheorem t"), built.body


def _wrong(guess: str) -> str:
    """The guess with its first number raised by 1."""
    m = next(re.finditer(r"[−-]?\d+(?:/\d+)?", guess.split("=", 1)[-1]))
    off = len(guess) - len(guess.split("=", 1)[-1])
    v = Fraction(m.group().replace("−", "-")) + 1
    text = (str(v.numerator) if v.denominator == 1 else f"{v.numerator}/{v.denominator}").replace("-", "−")
    return guess[:off + m.start()] + text + guess[off + m.end():]


@pytest.mark.parametrize("stage", ("80.10", "81.16", "83.12", "84.16", "84.17"))
def test_a_value_op_refuses_a_guess_that_is_not_its_value(drawer, fam, stage):
    for seed in range(1, 41):
        dr = drawer.draw_lane(stage, _lane(stage), seed)
        with pytest.raises(E.EmitError) as exc:
            _emit(fam, stage, seed, dr.question, _wrong(E.guess_of(dr.answer)))
        assert exc.value.code == "value_disagrees", (stage, seed, exc.value.detail)


_OUTCOMES = {"81.9": ("metric", "not_metric"), "84.13": ("inverse_reversal_holds", "inverse_reversal_violated"),
             "84.15": ("attained", "no_solution")}


@pytest.mark.parametrize("stage", sorted(_OUTCOMES))
def test_a_verdict_op_refuses_the_other_outcome(drawer, fam, stage):
    seen = set()
    for seed in range(1, 61):
        dr = drawer.draw_lane(stage, _lane(stage), seed)
        seen.add(dr.answer)
        for other in _OUTCOMES[stage]:
            if other == dr.answer:
                continue
            with pytest.raises(E.EmitError) as exc:
                _emit(fam, stage, seed, dr.question, other)
            assert exc.value.code == "verdict_disagrees", (stage, seed, other, exc.value.detail)
    assert seen == set(_OUTCOMES[stage]), seen


def _build(op, question, refs, guess, outcome=None):
    atoms = T.transcribe(question)
    args = [atoms.ref(r) for r in refs]
    d = LL.LEAN_OPS[op]
    lits = [LL.Lit(g.replace("−", "-")) for g in guess]
    return d.build(args, outcome, lits) if d.kind == "verdict" else d.build(args, lits)


@pytest.mark.parametrize("op,question,refs,outcome,guess,match", [
    ("b80_atom_integral", "mu: a=1, b=6. f: a=2, c=3. Find ∫f dμ.", ["e1", "e2", "e3", "e4"], None, ["20"], "differ"),
    ("b80_atom_integral", "mu: a=1, b=−6. f: a=2, b=3. Find ∫f dμ.", ["e1", "e2", "e3", "e4"], None, ["-16"],
     "negative mass"),
    ("b80_atom_integral", "mu: a=1, b=6, c=1. f: a=2, b=3. Find ∫f dμ.", ["e1", "e2", "e3", "e4", "e5"], None, ["20"],
     "a mass and a value"),
    ("b80_atom_integral", "mu: a=1, b=6, c=1, d=1, e=1. f: a=1, b=1, c=1, d=1, e=1. Find.",
     [f"e{i}" for i in range(1, 11)], None, ["10"], "2 to 4"),
    ("b81_metric_axioms", "Points 1..3 with d(1,2)=2, d(1,3)=1, d(2,3)=2. Decide.",
     [f"n{i}" for i in range(1, 11)], "metric", [], "start"),
    ("b81_metric_axioms", "Points 0..2 with d(0,2)=2, d(0,1)=1, d(1,2)=2. Decide.",
     [f"n{i}" for i in range(1, 11)], "metric", [], "order"),
    ("b81_metric_axioms", "Points 0..2 with d(0,1)=2, d(0,2)=1. Decide.", [f"n{i}" for i in range(1, 8)], "metric", [],
     "triples of 3 or 4"),
    ("b81_ball_card_open", "Points 0,1,2 with d(0,1)=2, d(0,2)=0, d(1,2)=1. B of radius 1 centered at 0. Find |B|.",
     [f"n{i}" for i in range(1, 15)], None, ["2"], "not positive"),
    ("b81_ball_card_open", "Points 0,1,2 with d(0,1)=2, d(0,2)=2, d(1,2)=1. B of radius 1 centered at 3. Find |B|.",
     [f"n{i}" for i in range(1, 15)], None, ["1"], "centre"),
    ("b81_ball_card_open_q", "Points 0,1,2 with d(0,1)=2, d(0,2)=2, d(1,2)=1. B of radius 2/4 centered at 0.",
     [f"n{i}" for i in range(1, 16)], None, ["1"], "lowest terms"),
    ("b83_int_square_min", "Integer range [5,−2]. Find the minimum of x².", ["n1", "n2"], None, ["0"], "empty"),
    ("b84_perm_inverse_reversal", "f={0↦0,1↦1,2↦1}; g={0↦0,1↦1,2↦2} (permutations).", ["d1", "d2"],
     "inverse_reversal_holds", [], "permutation"),
    ("b84_power_hit_square", "For r=1..3, f(r)=r to the square, taken mod 4. target=1.", ["n1", "n2", "n3"],
     "attained", [], "residue question"),
    ("b84_power_hit_cube", "For r=0..3, f(r)=r to the cube, taken mod 4. target=5.", ["n1", "n2", "n3"],
     "attained", [], "residue question"),
    ("b84_zmod_inverse", "a=4 mod m=26. Find the modular inverse.", ["n1", "n2"], None, ["7"], "no inverse"),
    ("b84_zmod_inverse", "a=30 mod m=26. Find the modular inverse.", ["n1", "n2"], None, ["7"], "0 < a < m"),
    ("b84_square_mod", "n=34. Find n² mod 1.", ["n1", "n2"], None, ["0"], "modulus"),
])
def test_an_op_refuses_an_instance_its_statement_does_not_describe(op, question, refs, outcome, guess, match):
    with pytest.raises(LL.LeanOpError) as exc:
        _build(op, question, refs, guess, outcome)
    assert exc.value.code == "op_arg_type", exc.value
    assert re.search(match, str(exc.value)), exc.value


@pytest.mark.parametrize("question,decided", [
    # d(0,1)=0 for two distinct points: the identity axiom fails (the generator never draws a 0)
    ("Points 0..2 with distances d(0,1)=0, d(0,2)=1, d(1,2)=1. Decide.", "not_metric"),
    # d(0,2)=3 > d(0,1) + d(1,2) = 2: the triangle inequality fails
    ("Points 0..2 with distances d(0,1)=1, d(0,2)=3, d(1,2)=1. Decide.", "not_metric"),
    # 2 ≤ 1 + 1 and every distance positive: a metric
    ("Points 0..2 with distances d(0,1)=1, d(0,2)=2, d(1,2)=1. Decide.", "metric"),
])
def test_the_metric_op_decides_each_axiom(question, decided):
    refs = [f"n{i}" for i in range(1, 11)]
    _build("b81_metric_axioms", question, refs, [], decided)
    other = next(o for o in _OUTCOMES["81.9"] if o != decided)
    with pytest.raises(LL.LeanOpError) as exc:
        _build("b81_metric_axioms", question, refs, [], other)
    assert exc.value.code == "verdict_disagrees", exc.value


def test_the_statements_write_the_question_s_own_object():
    st = _build("b80_atom_integral", "mu: a=3/2, b=1. f: a=−3, b=1/2. Find.", ["e1", "e2", "e3", "e4"], ["-4"]).statement
    assert ("MeasureTheory.integral ((3 / 2 : NNReal) • MeasureTheory.Measure.dirac 0 + (1 : NNReal) • "
            "MeasureTheory.Measure.dirac 1 : MeasureTheory.Measure (Fin 2)) ![(-3 : ℝ), 1 / 2] = ") in st.signature
    st = _build("b81_ball_card_closed_q",
                "Points 0,1,2 with d(0,1)=2, d(0,2)=1, d(1,2)=2 (a metric). Let B be the closed ball of radius 3/2 "
                "centered at 2.", [f"n{i}" for i in range(1, 16)], ["2"]).statement
    assert ("(Finset.univ.filter fun j : Fin 3 => (![![0, 2, 1], ![2, 0, 2], ![1, 2, 0]] : Fin 3 → Fin 3 → ℚ) 2 j ≤ "
            "3 / 2).card = 2") in st.signature
    built = _build("b84_perm_inverse_reversal", "f={0↦0,1↦1,2↦2}; g={0↦1,1↦2,2↦0} (permutations).", ["d1", "d2"], [],
                   "inverse_reversal_holds")
    assert built.statement.signature.startswith("theorem t (g : Equiv.Perm (Fin 3)) (h1 : g = c[0, 1, 2]) : "
                                                "g⁻¹ * (1 : Equiv.Perm (Fin 3))⁻¹ = (g * (1 : Equiv.Perm (Fin 3)))⁻¹")
    assert [o for o, _ in built.others] == ["inverse_reversal_violated"]
    built = _build("b84_perm_inverse_reversal", "f={0↦1,1↦0,2↦2}; g={0↦0,1↦2,2↦1} (permutations).", ["d1", "d2"], [],
                   "inverse_reversal_violated")
    assert "(f g : Equiv.Perm (Fin 3)) (h1 : f = c[0, 1]) (h2 : g = c[1, 2]) : g⁻¹ * f⁻¹ ≠ (g * f)⁻¹" in \
        built.statement.signature
    st = _build("b83_int_square_min", "Integer range [−5,6]. Find the minimum of x².", ["n1", "n2"], ["0"]).statement
    assert "IsLeast {v : ℤ | ∃ x : ℤ, -5 ≤ x ∧ x ≤ 6 ∧ v = x ^ 2} 0" in st.signature


def test_the_module_registers_its_ops():
    assert MINE == ["b80_atom_integral", "b81_ball_card_closed", "b81_ball_card_closed_q", "b81_ball_card_open",
                    "b81_ball_card_open_q", "b81_metric_axioms", "b83_int_square_min", "b84_perm_inverse_reversal",
                    "b84_power_hit_cube", "b84_power_hit_fourth", "b84_power_hit_square", "b84_square_mod",
                    "b84_zmod_inverse"]


@pytest.mark.parametrize("pin", PINS, ids=lambda p: f"{p['stage']}-s{p['seed']}")
def test_every_op_line_writes_its_pinned_record(fam, pin):
    lane = fam.blocks[(pin["stage"], pin["lane"])]["lean"]
    em = E.emit(lane, pin["question"], pin["guess"], LS.DrawKey(pin["stage"], pin["lane"], pin["seed"]))
    assert lane.op_lines[em.filled.bind_index].text == pin["op_line"]
    assert (em.kind, em.outcome) == (pin["kind"], pin["outcome"])
    assert em.body == pin["body"]
    extra, names = E.check_theorems(lane, em)
    assert (extra, list(names)) == (pin["checks"], pin["names"])
    marks = LL.answer_marks(lane, em, pin["question"])
    assert (marks.rule, [em.body[a:b] for a, b in marks.spans]) == (pin["rule"], pin["spans"])


def test_the_pins_cover_every_op_line_and_every_outcome(fam):
    lines = {(b.header["stage"], b.header["lane"], o.text) for by in fam.blocks.values() for b in by.values()
             if b.get("tool") == "lean" for o in b.op_lines}
    assert {(p["stage"], p["lane"], p["op_line"]) for p in PINS} == lines
    for (stage, lane), by in fam.blocks.items():
        block = by.get("lean")
        if block is None:
            continue
        outcomes = set(LS.pattern_outcomes(block)) | set(block.label_outcomes())
        if outcomes:
            assert outcomes <= {p["outcome"] for p in PINS if (p["stage"], p["lane"]) == (stage, lane)}, (stage, lane)


def test_every_answer_mark_lies_in_the_statement():
    """The weighted spans of every pin sit in the theorem's signature line, never in the proof (R-1)."""
    for p in PINS:
        sig = next(ln for ln in p["body"].split("\n") if ln.startswith("theorem t"))
        assert p["spans"] and all(s in sig for s in p["spans"]), (p["stage"], p["spans"])
