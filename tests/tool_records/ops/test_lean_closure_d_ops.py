"""W-RC53: the Lean op lanes of bands 53-56 and the ops of `ops/lean_closure_d.py`.

`fixtures/lean_closure_d_pins.json` pins one real draw per (op line, outcome, proof branch) of the Lean lane blocks of
`band-53-56-rounded-closure/rounded-closure-d.md`: the first draw of seeds 1-400 that the lane admits. Each pin holds
the question, the guess, the record body, the theorems checked beside `t` and the answer marks
(`ignored/spec03/w-rc53/tools/mkpins.py` writes the file). The AFTER admission kernel-checks every admitted body on
the 3070.

The other tests pin what the ops compute:

- a value op refuses a guess that is not its value (`value_disagrees`), and a verdict op refuses the other verdict
  (`verdict_disagrees`); 54.5 reuses `matrix_mul_vec` (`lean_analysis.py`), which leaves a wrong guess to the kernel;
- an op refuses an instance its statement does not describe (`op_arg_type`) before it writes a statement;
- the oracle: on real draws, each op accepts the value sympy (or the standard library, or a count) computes by its
  own route, so the op's arithmetic and the other route agree.
"""
from __future__ import annotations

import itertools
import json
import math
import re
import statistics
from fractions import Fraction
from pathlib import Path

import pytest
import sympy
from sympy.stats import Binomial, density

from olympiad_data.tool_records import admission as A
from olympiad_data.tool_records import emit as E
from olympiad_data.tool_records import family as F
from olympiad_data.tool_records import lane_spec as LS
from olympiad_data.tool_records.ops import lean as LL
from olympiad_data.tool_records.ops import transcribe as T

PINS = json.loads((Path(__file__).parent / "fixtures" / "lean_closure_d_pins.json").read_text())
FILE = "band-53-56-rounded-closure/rounded-closure-d.md"
MINE = sorted(n for n, o in LL.LEAN_OPS.items() if o.build.__module__.endswith("lean_closure_d"))
# ops of other modules the lane blocks reuse (STYLE §5.6, one statement form per concept)
REUSED = {"matrix_eigenvalues", "vector_projection", "basis_coordinates", "matrix_mul_vec"}
# 54.5's reused op types the guess and leaves the check to the kernel: a wrong guess builds the same statement with
# the wrong value, which the 3070 refuses (falsified once, `ignored/spec03/w-rc53/lean/wrong_54_5.out`)
KERNEL_CHECKED = {"matrix_mul_vec"}


@pytest.fixture(scope="module")
def fam():
    return F.load_family([F.TRACES / FILE])


@pytest.fixture(scope="module")
def drawer():
    from olympiad_data.tool_records.draw import Drawer

    return Drawer(1.0)


def _lane(fam, stage, lane):
    block = fam.blocks[(stage, lane)]["lean"]
    assert block.is_op_lane, f"{stage} {lane} is not an op lane"
    return block


def _emit(fam, pin, guess=None):
    lane = _lane(fam, pin["stage"], pin["lane"])
    return lane, E.emit(lane, pin["question"], pin["guess"] if guess is None else guess,
                        LS.DrawKey(pin["stage"], pin["lane"], pin["seed"]))


def _id(p):
    return f"{p['stage']}-{p['outcome']}-{p['branch'] or 'x'}-s{p['seed']}"


def _op_of(pin) -> str:
    return re.match(r"(?:.* => )?(\w+)\(", pin["op_line"]).group(1)


# ---------------------------------------------------------------- pins

@pytest.mark.parametrize("pin", PINS, ids=_id)
def test_every_op_line_writes_its_pinned_record(fam, pin):
    lane, em = _emit(fam, pin)
    assert lane.op_lines[em.filled.bind_index].text == pin["op_line"]
    assert (em.kind, em.outcome) == (pin["kind"], pin["outcome"])
    assert em.body == pin["body"]
    extra, names = E.check_theorems(lane, em)
    assert (extra, list(names)) == (pin["checks"], pin["names"])
    marks = LL.answer_marks(lane, em, pin["question"])
    assert (marks.rule, [em.body[a:b] for a, b in marks.spans]) == (pin["rule"], pin["spans"])


def test_the_pins_cover_every_op_line_and_every_outcome(fam):
    """Every op line of every Lean lane block has a pin, and every outcome a lane declares has one."""
    lines = {(b.header["stage"], b.header["lane"], o.text) for by in fam.blocks.values() for b in by.values()
             if b.get("tool") == "lean" for o in b.op_lines}
    pinned = {(p["stage"], p["lane"], p["op_line"]) for p in PINS}
    assert pinned == lines
    for (stage, lane), by in fam.blocks.items():
        block = by.get("lean")
        if block is None:
            continue
        outcomes = set(LS.pattern_outcomes(block)) | set(block.label_outcomes())
        if outcomes:
            assert {p["outcome"] for p in PINS if (p["stage"], p["lane"]) == (stage, lane)} >= outcomes, (stage, lane)


def test_the_pins_cover_every_proof_branch():
    """Each case of a proof the op writes has a pin: 53.2 both verdicts, 53.4 on and off the support, 54.1 every
    rank, 54.2.5 the powers 2-4, 56.2 one to four counts, 56.3 a trivial quotient, 56.5 a product whose difference
    from its representative is a multiple of x² + c over ℤ (`ring`) and one that needs the reduction mod p
    (`reduce_mod_char`), 56.6 one and two roots and irreducible."""
    got = {(p["stage"], p["outcome"], p["branch"]) for p in PINS}
    v = LS.VALUE_OUTCOME
    want = {("53.4", v, "k<=n"), ("53.4", v, "k>n"), ("56.3", v, "trivial"), ("56.3", v, "nontrivial"),
            ("56.5", v, "ring"), ("56.5", v, "reduce_mod_char"),
            ("56.6", v, "1 roots"), ("56.6", v, "2 roots"), ("56.6", "irreducible", ""),
            ("53.2", "independent", ""), ("53.2", "dependent", "")}
    want |= {("54.1", v, f"rank {r}") for r in range(4)} | {("54.2.5", v, f"k={k}") for k in (2, 3, 4)}
    want |= {("56.2", v, f"{c} counts") for c in (1, 2, 3, 4)}
    assert want <= got, sorted(want - got)


def test_the_module_registers_every_op_a_pin_uses():
    used = {_op_of(p) for p in PINS}
    assert used == set(MINE) | REUSED
    assert not REUSED & set(MINE)


def test_every_answer_mark_lies_in_the_statement():
    """The weighted spans of every pin sit in the theorem's signature line, never in the proof (R-1)."""
    for p in PINS:
        sig = next(ln for ln in p["body"].split("\n") if ln.startswith("theorem t"))
        assert p["spans"] and all(s in sig for s in p["spans"]), (p["stage"], p["spans"])


def _statement_span(body: str) -> tuple:
    """(start, end) of the proposition of `theorem t`: after the ` : ` at bracket depth 0, before ` := by`."""
    i = body.index("theorem t") + len("theorem t")
    depth = 0
    for k in range(i, len(body)):
        ch = body[k]
        depth += ch in "([{⟨" and 1 or 0
        depth -= ch in ")]}⟩" and 1 or 0
        if depth == 0 and body.startswith(" : ", k):
            return k + 3, body.index(" := by", k)
    raise AssertionError("no top-level ` : ` in the signature")


_NAMED = re.compile(r"\b([A-Za-z]\w*)=(\[\[[^\]]*\](?:,\[[^\]]*\])*\]|\[[^\[\]]*\]|\([^()]*\))")


def _lean_literal(data: str) -> str:
    """A question matrix or vector as the Lean literal text the statement writes (`!![a, b; c, d]`, `[a, b]`)."""
    data = data.replace("−", "-")
    if data.startswith("[["):
        rows = re.findall(r"\[([^\[\]]*)\]", data)
        return "!![" + "; ".join(", ".join(x.strip() for x in r.split(",")) for r in rows) + "]"
    return "[" + ", ".join(x.strip() for x in data[1:-1].split(",")) + "]"


@pytest.mark.parametrize("pin", PINS, ids=_id)
def test_a_named_object_used_twice_is_a_binder(fam, pin):
    """STYLE §5.2: a question object named by a letter and defined by a literal is a binder with its defining
    hypothesis when the statement uses it twice or more; written in place it may appear once. 54.2.3 first wrote
    P in place twice; L68 checks only the converse (a binder used once). The body is the op's, emitted now."""
    _, em = _emit(fam, pin)
    sig = em.body.split(":= by")[0]
    for name, data in _NAMED.findall(pin["question"]):
        lit = _lean_literal(data)
        if f"({name} : " in sig:
            assert sig.count(lit) == 1, (name, lit, sig)  # the defining hypothesis only
        else:
            assert sig.count(lit) <= 1, (name, lit, sig)


@pytest.mark.parametrize("pin", PINS, ids=_id)
def test_every_weighted_span_lies_in_the_proposition(fam, pin):
    """The weight of a value or a verdict lands on tokens of the proposition, never on the binders or on the `:`
    between them and it (the wave-3 lesson: a verdict whose classes bind A differently puts its weight on `:`)."""
    lane, em = _emit(fam, pin)
    marks = LL.answer_marks(lane, em, pin["question"])
    lo, hi = _statement_span(em.body)
    assert marks.spans and all(lo <= a and b <= hi for a, b in marks.spans), (pin["stage"], marks.spans, (lo, hi))


def test_the_named_step_is_in_the_statement(fam):
    """N-45/N-58: 55.1 asks for the sum via the induction identity T(k)=k(k+1)/2 and 56.1 for the orbit via
    orbit-stabilizer; each statement holds that step, not only the value. The record is emitted by the op now, not
    read from the pins."""
    seen = set()
    for p in PINS:
        if p["stage"] not in ("55.1", "56.1"):
            continue
        _, em = _emit(fam, p)
        sig = next(ln for ln in em.body.split("\n") if ln.startswith("theorem t"))
        if p["stage"] == "55.1":
            assert "(∀ m : ℕ, ∑ k ∈ Finset.Icc 1 m, k = m * (m + 1) / 2) ∧ " in sig
            assert "  induction m with" in em.body
        if p["stage"] == "56.1":
            assert re.search(r"\.card \* \(Finset\.univ\.filter fun g : Fin \d+ => .* = \d+\)\.card = \d+ := by$", sig)
        seen.add(p["stage"])
    assert seen == {"55.1", "56.1"}


# ---------------------------------------------------------------- refusals of a wrong guess

def _bump(num: str) -> str:
    """A number of a guess plus one, in the same notation (lowest terms, U+2212)."""
    v = Fraction(num.replace("−", "-")) + 1
    text = str(abs(v.numerator)) + ("" if v.denominator == 1 else f"/{v.denominator}")
    return ("−" if v < 0 else "") + text


def _wrong(guess: str) -> str:
    """The guess with its last number raised by one (`98/9` → `107/9`, `1,11` → `1,12`, `16;32` → `16;33`)."""
    m = list(re.finditer(r"−?\d+(?:/\d+)?", guess))[-1]
    return guess[:m.start()] + _bump(m.group()) + guess[m.end():]


_NUMERIC = [p for p in PINS if re.search(r"\d", p["guess"])]


@pytest.mark.parametrize("pin", [p for p in _NUMERIC if _op_of(p) in KERNEL_CHECKED], ids=_id)
def test_the_reused_mul_vec_op_writes_the_wrong_guess_into_the_statement(fam, pin):
    wrong = _wrong(pin["guess"])
    lane, em = _emit(fam, pin, guess=wrong)
    sig = next(ln for ln in em.body.split("\n") if ln.startswith("theorem t"))
    assert sig.endswith(" = ![-10, -5] := by"), sig
    assert em.body.replace("![-10, -5] := by", "![-10, -6] := by") == pin["body"]


@pytest.mark.parametrize("pin", [p for p in _NUMERIC if _op_of(p) not in KERNEL_CHECKED], ids=_id)
def test_an_op_refuses_a_guess_that_is_not_its_value(fam, pin):
    with pytest.raises(E.EmitError) as exc:
        _emit(fam, pin, guess=_wrong(pin["guess"]))
    assert exc.value.code == "value_disagrees", exc.value.detail


_DEFINITENESS = ("positive_definite", "negative_definite", "indefinite", "semidefinite")


@pytest.mark.parametrize(("pin", "other"), [(p, o) for p in PINS if p["stage"] == "54.4" for o in _DEFINITENESS
                                           if o != p["guess"]],
                         ids=lambda x: _id(x) if isinstance(x, dict) else x)
def test_the_definiteness_op_refuses_every_other_label(fam, pin, other):
    with pytest.raises(E.EmitError) as exc:
        _emit(fam, pin, guess=other)
    assert exc.value.code == "verdict_disagrees", exc.value.detail


@pytest.mark.parametrize("pin", [p for p in PINS if p["stage"] == "53.2"], ids=_id)
def test_the_events_op_refuses_the_other_verdict(fam, pin):
    with pytest.raises(E.EmitError) as exc:
        _emit(fam, pin, guess="dependent" if pin["guess"] == "independent" else "independent")
    assert exc.value.code == "verdict_disagrees", exc.value.detail


def test_the_events_lane_drops_exactly_the_disjoint_and_impossible_draws(drawer, fam):
    """53.2: |A∩B| = 0 (the question's three labels give no precedence when a disjoint pair is also dependent) and
    |A| + |B| − |A∩B| > |Ω| (no events have those sizes, so every ∀ statement is vacuous) are degenerate, and
    nothing else is; the op refuses the same instances."""
    block = _lane(fam, "53.2", "rounded_closure_53_2")
    kinds = {"disjoint": 0, "impossible": 0, "kept": 0}
    for seed in range(1, 401):
        d = drawer.draw_lane("53.2", "rounded_closure_53_2", seed)
        omega, a, b, ab = (int(x.value) for x in T.transcribe(d.question).numbers)
        kind = "disjoint" if ab == 0 else ("impossible" if a + b - ab > omega else "kept")
        kinds[kind] += 1
        assert (A.predicate_hit(block, d) is not None) == (kind != "kept"), (seed, d.question)
        if kind != "kept":
            with pytest.raises(LL.LeanOpError) as exc:
                _build("events_independence", d.question, ("n1", "n2", "n3", "n4"), "dependent")
            assert exc.value.code == "op_arg_type", (seed, exc.value)
    assert all(kinds.values()), kinds


def _ints(text: str) -> list:
    return [int(x.replace("−", "-")) for x in re.findall(r"−?\d+", text)]


def _group(pattern: str, q: str) -> list:
    return _ints(re.search(pattern, q).group(1))


# (stage, the copy as the question's text shows it, its count over seeds 1-400, how the answer copies the question)
_COPY_DRAWS = [
    ("54.2.5", lambda q: _group(r"A=(\[\[.*?\]\])", q)[:2] == [1, 1], 16,
     lambda q, a: a == "1;" + re.search(r"k=(\d+)", q).group(1)),
    ("54.5", lambda q: "coords=(0,0)" in q, 6, lambda q, a: a == "0,0"),
    ("54.6", lambda q: _group(r"b=\((.*?)\)", q)[0] == 0, 27,
     lambda q, a: a == re.search(r"b=\((.*?)\)", q).group(1)),
    ("56.4", lambda q: min(_group(r"a=(\d+)", q)[0], _group(r"b=(\d+)", q)[0]) < 2, 36,
     lambda q, a: a in ("0", str(_group(r"a=(\d+)", q)[0]), str(_group(r"b=(\d+)", q)[0]))),
    ("56.5", lambda q: any(re.search(rf"{v}=0x\+[01]\b", q) for v in "ab"), 91,
     lambda q, a: a == "0,0" or any(a == "{},{}".format(*_group(rf"{v}=(\d+x\+\d+)", q)) for v in "ab")),
]


@pytest.mark.parametrize("stage,copy,count,copies", _COPY_DRAWS, ids=[c[0] for c in _COPY_DRAWS])
def test_a_lane_drops_exactly_the_draws_an_identity_or_zero_operand_makes_a_copy(drawer, fam, stage, copy, count,
                                                                               copies):
    """An operand that is the operation's identity or zero (a 1 or 0 factor, a zero vector, b₁ = 0 in forward
    substitution, the unipotent Jordan block) makes the answer a copy of the question: 56.5 `a=0x+1, b=2x+3` →
    `2,3`. The `degenerate:` line drops those draws and nothing else; the copy is read here from the question's text,
    not from the transcriber's numbers the predicate reads."""
    lane = f"rounded_closure_{stage.replace('.', '_')}"
    block = _lane(fam, stage, lane)
    dropped = 0
    for seed in range(1, 401):
        d = drawer.draw_lane(stage, lane, seed)
        hit = copy(d.question)
        dropped += hit
        assert (A.predicate_hit(block, d) is not None) == hit, (seed, d.question)
        if hit:
            assert copies(d.question, d.answer), (seed, d.question, d.answer)
    assert dropped == count, dropped


def test_the_projection_lane_drops_exactly_the_parallel_draws(drawer, fam):
    """54.3: when v is parallel to u (u₁v₂ = u₂v₁, v = 0 included) the projection is v itself, a copy of the question
    (`u=(−3,−1), v=(−3,−1)` → `−3,−1`); the `degenerate:` line drops those draws and nothing else. The reused
    `vector_projection` proof also fails on u = v (the kernel leaves `‖u‖ ^ 2 / ‖u‖ ^ 2 = 1`)."""
    block = _lane(fam, "54.3", "rounded_closure_54_3")
    dropped = 0
    for seed in range(1, 401):
        d = drawer.draw_lane("54.3", "rounded_closure_54_3", seed)
        u1, u2, v1, v2 = (int(x.value) for x in T.transcribe(d.question).numbers)
        parallel = u1 * v2 == u2 * v1
        dropped += parallel
        assert (A.predicate_hit(block, d) is not None) == parallel, (seed, d.question)
        if parallel:
            assert d.answer == f"{v1},{v2}".replace("-", "−"), (seed, d.answer)
    assert dropped == 23, dropped


@pytest.mark.parametrize("pin", [p for p in PINS if p["stage"] == "56.6"], ids=_id)
def test_the_roots_op_refuses_the_other_verdict(fam, pin):
    """A rooted x² + c refuses `irreducible`; an irreducible one refuses a root set."""
    with pytest.raises(E.EmitError) as exc:
        _emit(fam, pin, guess="1" if pin["guess"] == "irreducible" else "irreducible")
    assert exc.value.code == "verdict_disagrees", exc.value.detail


# ---------------------------------------------------------------- refusals of an instance

def _build(op, question, refs, outcome=None, value=()):
    atoms = T.transcribe(question)
    args = [atoms.ref(r) for r in refs]
    lits = [LL.Lit(v) for v in value]
    return LL.LEAN_OPS[op].build(args, outcome, lits) if outcome is not None else LL.LEAN_OPS[op].build(args, lits)


@pytest.mark.parametrize("op,question,refs,outcome,value,match", [
    # 53.2: |A| + |B| − |A∩B| = 18 > |Ω| = 15
    ("events_independence", "Classify A,B: independent, disjoint, or dependent. Data: |Ω|=15, |A|=9, |B|=14, "
     "|A∩B|=5.", ("n1", "n2", "n3", "n4"), "dependent", (), "not the sizes"),
    # 53.3: n is not the size of the data
    ("variance_definition", "Compute the population variance as an exact fraction. Data: data=[9,1,4], n=4.",
     ("d1", "n4"), None, ("98/9",), "is not the size"),
    # 53.4: p = 5/4 is no probability
    ("binomial_point_mass", "Give the binomial point probability, or 0 outside support. Data: X~Bin(4,5/4), k=3.",
     ("n2", "n3", "n4", "n5"), None, ("0",), "is not a binomial point mass"),
    # 54.1: a 2x2 matrix
    ("rank_and_nullity", "Give the rank and nullity of A. Data: A=[[1,2],[3,4]].", ("d1",), None, ("2", "0"),
     "3"),
    # 54.2.3: a singular P; a D that is not diagonal
    ("similarity_product", "Compute A=P·D·P⁻¹ and give its entries. Data: P=[[1,2],[2,4]], D=[[5,0],[0,1]].",
     ("d1", "d2"), None, ("0", "0", "0", "0"), "invertible"),
    ("similarity_product", "Compute A=P·D·P⁻¹ and give its entries. Data: P=[[1,1],[0,1]], D=[[5,1],[0,1]].",
     ("d1", "d2"), None, ("0", "0", "0", "0"), "diagonal"),
    # 54.2.5: not a Jordan block (two eigenvalues)
    ("jordan_power_top_row", "Give the top row of the Jordan block raised to the k-th power. Data: A=[[2,1],[0,3]], "
     "k=2.", ("d1", "n5"), None, ("4", "5"), "is not"),
    # 54.4: not symmetric
    ("definiteness_class", "Classify the definiteness of the symmetric matrix. Data: A=[[4,3],[2,4]].", ("d1",),
     "positive_definite", (), "not symmetric"),
    # 55.1: the identity is not T(k)=k(k+1)/2
    ("triangular_sum", "Compute the triangular sum via the induction identity. Data: T(k)=k(k+2)/2, n=10.",
     ("n1", "n2", "n3"), None, ("55",), "the 1 and 2"),
    # 55.5.1: coins not ascending
    ("coin_change_ways", "Count unordered ways to make the target from the coins. Data: coins=\\{4,1\\}, target=9.",
     ("d1", "n3"), None, ("3",), "distinct ascending"),
    # 55.5.2: the path does not end at the far corner
    ("grid_paths_avoiding", "Count monotone lattice paths avoiding the blocked cell. Data: grid 3×3 from (0,0) to "
     "(2,1), block=(1,1).", tuple(f"n{k}" for k in range(1, 9)), None, ("1",), "corners"),
    # 56.1: x + 2g mod 6 with g ∈ Z_4 is no action (4·2 ≢ 0 mod 6)
    ("orbit_size_translation", "Give the orbit size via orbit-stabilizer. Data: G=Z_4, X=Z_6, g·x=x+g·2 mod 6, "
     "point=1.", ("n1", "n2", "n3", "n4", "n5"), None, ("3",), "is not an action"),
    # 56.2: 24 is not 2^1·12 with 2 ∤ 12
    ("sylow_admissible_counts", "List the admissible Sylow counts n_p. Data: |G|=24=2^1·12, p=2.",
     ("n1", "n2", "n3", "n4", "n5"), None, ("{1, 3}",), "p ∤ m"),
    # 56.3: a generator outside Z_n
    ("zmod_quotient_cyclic", "Give the order of the quotient group G/H. Data: G=Z_8, H=⟨9⟩.", ("n1", "n2"), None,
     ("1",), "outside"),
    # 56.4: d does not divide n
    ("quotient_ring_product", "Multiply the representatives in the quotient ring. Data: R=Z_8, ideal=(3), a=2, b=2.",
     ("n1", "n2", "n3", "n4"), None, ("1",), "d ∣ n"),
    # 56.5: F_6 is not a field
    ("quadratic_quotient_product", "Multiply and reduce in the toy field extension. Data: F_6[x]/(x²+1), a=2x+3, "
     "b=4x+1.", ("n1", "n2", "n3", "n4", "n5", "n6"), None, ("2", "1"), "prime"),
    # 56.6: p = 9 is not prime
    ("roots_or_irreducible", "Find the roots over F_p, or declare irreducible. Data: f(x)=x²+1, p=9.", ("n1", "n2"),
     "irreducible", (), "not a prime"),
])
def test_an_op_refuses_an_instance_its_statement_does_not_describe(op, question, refs, outcome, value, match):
    with pytest.raises(LL.LeanOpError, match=match) as exc:
        _build(op, question, refs, outcome, value)
    assert exc.value.code == "op_arg_type", exc.value


# ---------------------------------------------------------------- the oracle: another route on real draws

def _q(x) -> str:
    """A rational as the Lean literal the lane reads (`-7 / 2`)."""
    x = sympy.Rational(x)
    return str(x.p) if x.q == 1 else f"{x.p} / {x.q}"


def _set(values) -> str:
    return "{" + ", ".join(str(v) for v in sorted(values)) + "}"


def _mat(atom) -> sympy.Matrix:
    return sympy.Matrix(sympy.sympify(atom.text.replace("−", "-")))


def _vec(atom) -> sympy.Matrix:
    return sympy.Matrix(list(sympy.sympify(atom.text.replace("−", "-"))))


def _oracle(stage: str, atoms, op_line: str):
    """(op, refs, outcome, hole texts) of the other route for a draw."""
    n = lambda k: int(atoms.ref(f"n{k}").value)  # noqa: E731
    refs = LS.parse_op_line(op_line).refs()
    if stage == "53.2":
        o, a, b, i = (n(k) for k in range(1, 5))
        independent = Fraction(i, o) == Fraction(a, o) * Fraction(b, o)  # P(A∩B) = P(A) P(B) for equally likely outcomes
        return "events_independence", refs, "independent" if independent else "dependent", ()
    if stage == "53.3":
        xs = [int(v) for v in re.findall(r"-?\d+", atoms.ref("d1").text.replace("−", "-"))]
        return "variance_definition", refs, None, (_q(statistics.pvariance([Fraction(x) for x in xs])),)
    if stage == "53.4":
        trials, k = n(2), n(5)
        mass = density(Binomial("X", trials, sympy.Rational(n(3), n(4))))
        return "binomial_point_mass", refs, None, (_q(mass(k) if k <= trials else 0),)
    if stage == "54.1":
        a = _mat(atoms.ref("d1"))
        return "rank_and_nullity", refs, None, (str(a.rank()), str(len(a.nullspace())))
    if stage == "54.2.3":
        p, d = _mat(atoms.ref("d1")), _mat(atoms.ref("d2"))
        return "similarity_product", refs, None, tuple(_q(x) for x in p * d * p.inv())
    if stage == "54.2.5":
        a = _mat(atoms.ref("d1")) ** n(5)
        return "jordan_power_top_row", refs, None, (str(a[0, 0]), str(a[0, 1]))
    if stage == "54.4":
        a = _mat(atoms.ref("d1"))
        label = ("positive_definite" if a.is_positive_definite else "negative_definite" if a.is_negative_definite
                 else "indefinite" if a.is_indefinite else "semidefinite")
        return "definiteness_class", refs, label, ()
    if stage == "55.1":
        return "triangular_sum", refs, None, (str(sum(range(n(3) + 1))),)
    if stage == "55.5.1":
        coins = [int(v) for v in re.findall(r"\d+", atoms.ref("d1").text)]
        target = int(atoms.numbers[-1].value)
        ways = sum(1 for xs in itertools.product(*(range(target // c + 1) for c in coins))
                   if sum(c * x for c, x in zip(coins, xs)) == target)
        return "coin_change_ways", refs, None, (str(ways),)
    if stage == "55.5.2":
        r, c, br, bc = n(1), n(2), n(7), n(8)
        steps = (r - 1) + (c - 1)
        count = 0
        for downs in itertools.combinations(range(steps), r - 1):
            i = j = 0
            cells = {(0, 0)}
            for s in range(steps):
                i, j = (i + 1, j) if s in downs else (i, j + 1)
                cells.add((i, j))
            count += (br, bc) not in cells
        return "grid_paths_avoiding", refs, None, (str(count),)
    if stage == "56.1":
        g, m, k, p = n(1), n(2), n(3), n(5)
        stab = sum(1 for x in range(g) if (p + x * k) % m == p)
        return "orbit_size_translation", refs, None, (str(g // stab),)  # orbit-stabilizer
    if stage == "56.2":
        p, m = n(2), n(4)
        return "sylow_admissible_counts", refs, None, (_set(x for x in sympy.divisors(m) if x % p == 1 % p),)
    if stage == "56.3":
        return "zmod_quotient_cyclic", refs, None, (str(math.gcd(n(1), n(2))),)  # |Z_n / ⟨h⟩| = gcd(n, h)
    if stage == "56.4":
        return "quotient_ring_product", refs, None, (str(n(3) * n(4) % n(2)),)
    if stage == "56.5":
        p, c, a1, a0, b1, b0 = (n(k) for k in range(1, 7))
        x = sympy.Symbol("x")
        r = sympy.rem((a1 * x + a0) * (b1 * x + b0), x ** 2 + c, modulus=p, symmetric=False)
        return "quadratic_quotient_product", refs, None, (str(r.coeff(x, 1)), str(r.coeff(x, 0)))
    if stage == "56.6":
        c, p = n(1), n(2)
        x = sympy.Symbol("x")
        if sympy.Poly(x ** 2 + c, x, modulus=p).is_irreducible:
            return "roots_or_irreducible", refs, "irreducible", ()
        # the roots from the linear factors of sympy's factorisation over F_p (x − r, or x + r' with r = −r')
        _, factors = sympy.factor_list(x ** 2 + c, x, modulus=p)
        found = set()
        for f, mult in factors:
            poly = sympy.Poly(f, x)
            assert poly.degree() == 1, f
            found.add(int(-poly.all_coeffs()[1] * sympy.mod_inverse(poly.all_coeffs()[0], p)) % p)
        return "roots_or_irreducible", refs, LS.VALUE_OUTCOME, (_set(found),)
    raise KeyError(stage)


ORACLE = ["53.2", "53.3", "53.4", "54.1", "54.2.3", "54.2.5", "54.4", "55.1", "55.5.1", "55.5.2", "56.1", "56.2", "56.3",
          "56.4", "56.5", "56.6"]


@pytest.mark.parametrize("stage", ORACLE)
def test_each_op_accepts_the_value_the_other_route_computes(drawer, fam, stage):
    """On the first 40 admitted draws of seeds 1-400, the op builds its statement for the other route's value (it
    would raise `value_disagrees` or `verdict_disagrees` otherwise), and the statement is the record of the DSL
    guess."""
    lane = f"rounded_closure_{stage.replace('.', '_')}"
    block = _lane(fam, stage, lane)
    checked = 0
    for seed in range(1, 401):
        dr = drawer.draw_lane(stage, lane, seed)
        if dr is None or A.predicate_hit(block, dr) is not None:
            continue
        atoms = T.transcribe(dr.question)
        line = LS.select_op(block, dr.question)
        op, refs, outcome, holes = _oracle(stage, atoms, line.text)
        built = _build(op, dr.question, refs, outcome, holes)
        em = E.emit(block, dr.question, E.guess_of(dr.answer), LS.DrawKey(stage, lane, seed))
        assert built.statement.body(list(built.proof)) == em.body, (stage, seed)
        checked += 1
        if checked == 40:
            break
    assert checked == 40
