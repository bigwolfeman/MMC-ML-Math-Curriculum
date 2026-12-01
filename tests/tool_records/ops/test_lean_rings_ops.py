"""W-AA39: the Lean op lanes of bands 39 and 40 and the ops of `ops/lean_rings.py`.

`fixtures/lean_rings_pins.json` pins one real draw per (op line, lane) of the Lean lane blocks of
`band-39-rings/rings.md` and `band-40-algebra-assembly/algebra-assembly.md`: the first draw of seeds 1-400 that the
lane admits. Each pin holds the question, the guess, the record body, the theorems checked beside `t` and the answer
marks (`ignored/spec03/w-aa39/tools/mkpins.py` writes the file). The AFTER admission kernel-checks every admitted
body on the 3070.

The other tests pin what the ops compute:

- an op refuses a guess that is not its value (`value_disagrees`);
- an op refuses an instance its statement does not describe (`op_arg_type`) before it writes a statement;
- the oracle: on real draws, each op accepts the value `sympy` (or a plain search) computes by another route
  (`sympy.Mod`, `sympy.mod_inverse`, the least k with k·e ≡ 0, the cosets r + I counted as sets,
  `sympy.ntheory.modular.crt`), so the op's arithmetic and the other route agree.
"""
from __future__ import annotations

import json
import re
from pathlib import Path

import pytest
import sympy
from sympy.ntheory.modular import crt as sympy_crt

from olympiad_data.tool_records import emit as E
from olympiad_data.tool_records import family as F
from olympiad_data.tool_records import lane_spec as LS
from olympiad_data.tool_records.ops import lean as LL
from olympiad_data.tool_records.ops import transcribe as T

PINS = json.loads((Path(__file__).parent / "fixtures" / "lean_rings_pins.json").read_text())
FILES = ["band-39-rings/rings.md", "band-40-algebra-assembly/algebra-assembly.md"]
MINE = sorted(n for n, o in LL.LEAN_OPS.items() if o.build.__module__.endswith("lean_rings"))


@pytest.fixture(scope="module")
def fam():
    return F.load_family([F.TRACES / f for f in FILES])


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
    return f"{p['stage']}-{p['lane']}-s{p['seed']}"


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


def test_the_pins_cover_every_lean_lane_and_op_line(fam):
    lines = {(b.header["stage"], lane, o.text) for by in fam.blocks.values() for b in by.values()
             if b.get("tool") == "lean" for lane in b.header["lane"].split() for o in b.op_lines}
    pinned = {(p["stage"], p["lane"], p["op_line"]) for p in PINS}
    assert pinned == lines


def test_the_module_registers_every_op_a_pin_uses():
    used = {re.match(r"(?:.* => )?(\w+)\(", p["op_line"]).group(1) for p in PINS}
    assert used == set(MINE)


def test_every_answer_mark_lies_in_the_statement(fam):
    """The marks weigh the value holes of `theorem t …`, never a proof line (R-1)."""
    for pin in PINS:
        _, em = _emit(fam, pin)
        stmt_end = em.body.index(":= by")
        for a, b in LL.answer_marks(_lane(fam, pin["stage"], pin["lane"]), em, pin["question"]).spans:
            assert b <= stmt_end, (pin["stage"], em.body[a:b])


# ---------------------------------------------------------------- refusals of a wrong guess

def _wrong(guess: str) -> str:
    """The guess with its last number raised by one (`order=2` → `order=3`, `{1,5}` → `{1,6}`)."""
    m = list(re.finditer(r"\d+", guess))[-1]
    return guess[:m.start()] + str(int(m.group()) + 1) + guess[m.end():]


@pytest.mark.parametrize("pin", [p for p in PINS if p["kind"] != "verdict"], ids=_id)
def test_an_op_refuses_a_guess_that_is_not_its_value(fam, pin):
    with pytest.raises(E.EmitError) as exc:
        _emit(fam, pin, guess=_wrong(pin["guess"]))
    assert exc.value.code == "value_disagrees", exc.value.detail


_FLIP = {"field": "not_field", "not_field": "field", "domain": "not_domain", "not_domain": "domain"}


@pytest.mark.parametrize("pin", [p for p in PINS if p["kind"] == "verdict"], ids=_id)
def test_a_verdict_op_refuses_the_other_outcome(fam, pin):
    """W-GFIX39: 39.6, 39.7 and 40.11 answer a verdict label; the other label is refused (`verdict_disagrees`)."""
    with pytest.raises(E.EmitError) as exc:
        _emit(fam, pin, guess=_FLIP[pin["guess"]])
    assert exc.value.code == "verdict_disagrees", exc.value.detail


def test_the_verdict_pins_hold_both_outcomes_of_each_lane():
    by = {}
    for p in PINS:
        if p["kind"] == "verdict":
            by.setdefault((p["stage"], p["lane"]), set()).add(p["outcome"])
    assert len(by) == 6 and all(len(v) == 2 for v in by.values()), by


# ---------------------------------------------------------------- refusals of an instance

def _build(op, question, refs, value=()):
    atoms = T.transcribe(question)
    args = [atoms.ref(r) for r in refs]
    return LL.LEAN_OPS[op].build(args, [LL.Lit(v) for v in value])


@pytest.mark.parametrize("op,question,refs,value,match", [
    # 39.1, 39.3: the elements must be representatives 0 … n − 1 of Z_n
    ("zmod_product", "Compute the product a·b in the stated ring. Data: Z_6, a=7, b=2.", ("n1", "n2", "n3"), ("2",),
     "not all representatives"),
    ("zmod_product", "Compute the product a·b in the stated ring. Data: Z_70, a=7, b=2.", ("n1", "n2", "n3"), ("14",),
     "outside the rings this op states"),
    ("zmod_sum_product", "Compute the sum and the product of a and b. Data: Z_6, a=3, b=6.", ("n1", "n2", "n3"),
     ("3", "0"), "not all representatives"),
    # 39.4: Z_1 is the zero ring
    ("zmod_units", "List the units of the stated ring. Data: Z_1.", ("n1",), ("∅",), "outside the rings this op states"),
    # 40.2: the element must be a residue of Z_n
    ("zmod_add_order", "Compute the order of the stated element. Data: Z_6, element=9.", ("n1", "n2"), ("2",),
     "not all representatives"),
    # 39.9, 40.9: a listed set that is not an ideal, or that lists an element twice
    ("quotient_ring_order", "Find the order of the quotient ring R/I. Data: Z_12, I={0,3}.", ("n1", "d1"), ("6",),
     "is not an ideal"),
    ("quotient_ring_order", "Find the order of the quotient ring R/I. Data: Z_12, I={0,6,6}.", ("n1", "d1"), ("6",),
     "lists an element twice"),
    ("quotient_ring_order", "Find the order of the quotient ring R/I. Data: Z_12, I={0,12}.", ("n1", "d1"), ("6",),
     "not all representatives"),
    # 40.5: a listed set that is not a subgroup
    ("quotient_group_order", "Find the order of the quotient G/H. Data: Z_12, H={0,4}.", ("n1", "d1"), ("6",),
     "is not a subgroup"),
    # 39.15, 40.3: x mod d is a map Z_n → Z_d only when d ∣ n; the codomain and the formula name one d
    ("mod_map_kernel_image", "Enumerate ker(f) and im(f) for the stated map. Data: f:Z_10→Z_3, f(x)=x mod 3.",
     ("n1", "n2", "n3"), ("{0, 3, 6, 9}", "{0, 1, 2}"), "only when d ∣ n"),
    ("mod_map_kernel_image", "Enumerate ker(f) and im(f) for the stated map. Data: f:Z_12→Z_3, f(x)=x mod 4.",
     ("n1", "n2", "n3"), ("{0, 4, 8}", "{0, 1, 2, 3}"), "differ"),
    # 40.12
    ("mod_map_kernel", "For the stated ring map f, give ker(f). Data: Z_10, f(x)=x mod 4.", ("n1", "n2"),
     ("{0, 4, 8}",), "only when d ∣ n"),
    # 40.10: coprime moduli, the range 0 ≤ x < m₁m₂, residues below their moduli
    ("crt_in_range", "Solve the system for the unique residue in the stated range. Data: x≡1 (mod 4), x≡3 (mod 6), "
     "0≤x<24.", ("n1", "n2", "n3", "n4", "n5", "n6"), ("9",), "coprime"),
    ("crt_in_range", "Solve the system for the unique residue in the stated range. Data: x≡1 (mod 3), x≡3 (mod 5), "
     "0≤x<30.", ("n1", "n2", "n3", "n4", "n5", "n6"), ("13",), "coprime"),
    ("crt_in_range", "Solve the system for the unique residue in the stated range. Data: x≡4 (mod 3), x≡3 (mod 5), "
     "0≤x<15.", ("n1", "n2", "n3", "n4", "n5", "n6"), ("13",), "coprime"),
])
def test_an_op_refuses_an_instance_its_statement_does_not_describe(op, question, refs, value, match):
    with pytest.raises(LL.LeanOpError, match=match) as exc:
        _build(op, question, refs, value)
    assert exc.value.code == "op_arg_type", exc.value


# ---------------------------------------------------------------- the oracle: another route

def _set_lit(xs) -> str:
    xs = sorted(xs)
    return "{" + ", ".join(map(str, xs)) + "}" if xs else "∅"


def _num(atoms, k) -> int:
    return int(atoms.ref(f"n{k}").value)


def _listed(atoms) -> list:
    return [int(x) for x in re.findall(r"\d+", atoms.ref("d1").text)]


def _cosets(n: int, s: list) -> int:
    """The number of distinct cosets r + S of Z_n, as sets (Lagrange is not used)."""
    return len({frozenset((r + x) % n for x in s) for r in range(n)})


def _other_route(op: str, atoms):
    """(refs, hole texts) of a route the op does not take."""
    if op == "zmod_product":
        n, a, b = (_num(atoms, k) for k in (1, 2, 3))
        return ("n1", "n2", "n3"), (str(sympy.Mod(sympy.Integer(a) * b, n)),)
    if op == "zmod_sum_product":
        n, a, b = (_num(atoms, k) for k in (1, 2, 3))
        return ("n1", "n2", "n3"), (str(sympy.Mod(a + b, n)), str(sympy.Mod(sympy.Integer(a) * b, n)))
    if op == "zmod_units":
        n = _num(atoms, 1)
        units = []
        for k in range(n):
            try:
                sympy.mod_inverse(k, n)
                units.append(k)
            except ValueError:
                pass
        return ("n1",), (_set_lit(units),)
    if op == "zmod_add_order":
        n, e = _num(atoms, 1), _num(atoms, 2)
        return ("n1", "n2"), (str(next(k for k in range(1, n + 1) if k * e % n == 0)),)
    if op in ("quotient_ring_order", "quotient_group_order"):
        n = _num(atoms, 1)
        return ("n1", "d1"), (str(_cosets(n, _listed(atoms))),)
    if op == "mod_map_kernel_image":
        n, d = _num(atoms, 1), _num(atoms, 2)
        return ("n1", "n2", "n3"), (_set_lit(range(0, n, d)), _set_lit(range(d)))
    if op == "mod_map_kernel":
        n, d = _num(atoms, 1), _num(atoms, 2)
        return ("n1", "n2"), (_set_lit(range(0, n, d)),)
    if op == "crt_in_range":
        r1, m1, r2, m2 = (_num(atoms, k) for k in (1, 2, 3, 4))
        x, _ = sympy_crt([m1, m2], [r1, r2])
        return ("n1", "n2", "n3", "n4", "n5", "n6"), (str(int(x)),)
    raise KeyError(op)


ORACLE = sorted({(p["stage"], p["lane"]) for p in PINS if p["kind"] != "verdict"})


@pytest.mark.parametrize("stage,lane", ORACLE)
def test_each_op_accepts_the_value_the_other_route_computes(drawer, fam, stage, lane):
    """On the first 40 admitted draws of seeds 1-400, the op builds its statement for the other route's value (it
    would raise `value_disagrees` otherwise), and that statement is the record of the DSL guess."""
    from olympiad_data.tool_records import admission as A

    block = _lane(fam, stage, lane)
    checked = 0
    for seed in range(1, 401):
        dr = drawer.draw_lane(stage, lane, seed)
        if dr is None or A.predicate_hit(block, dr) is not None:
            continue
        atoms = T.transcribe(dr.question)
        em = E.emit(block, dr.question, E.guess_of(dr.answer), LS.DrawKey(stage, lane, seed))
        op = re.match(r"(?:.* => )?(\w+)\(", block.op_lines[em.filled.bind_index].text).group(1)
        refs, holes = _other_route(op, atoms)
        built = _build(op, dr.question, refs, holes)
        assert built.statement.body(list(built.proof)) == em.body, (stage, seed)
        checked += 1
        if checked == 40:
            break
    assert checked >= 5, (stage, lane, checked)


# ---------------------------------------------------------------- W-GFIX39: the field and domain verdicts


@pytest.mark.parametrize("op,question,match", [
    ("zmod_field_verdict", "Is the stated ring a field? Data: Z_1.", "outside the rings"),
    ("zmod_domain_verdict", "Is the stated ring an integral domain? Data: Z_1.", "outside the rings"),
])
def test_a_verdict_op_refuses_the_zero_ring(op, question, match):
    atoms = T.transcribe(question)
    with pytest.raises(LL.LeanOpError, match=match) as exc:
        LL.LEAN_OPS[op].build([atoms.ref("n1")], "field" if "field" in op else "domain", [])
    assert exc.value.code == "op_arg_type", exc.value


VERDICTS = sorted({(p["stage"], p["lane"]) for p in PINS if p["kind"] == "verdict"})


@pytest.mark.parametrize("stage,lane", VERDICTS)
def test_each_verdict_is_the_outcome_sympy_gives(drawer, fam, stage, lane):
    """Every admitted draw of seeds 1-400: the outcome is `field` (`domain`) exactly when `sympy.isprime(n)`, the
    statement is `IsField (ZMod n)` (`IsDomain`) or its negation, and a negative proof names the least non-unit k
    (`sympy.gcd(k, n) > 1`) or the least zero-divisor pair (a proof line, never a statement value)."""
    block = _lane(fam, stage, lane)
    label = "field" if "field" in block.op_lines[0].text else "domain"
    checked = 0
    for seed in range(1, 401):
        dr = drawer.draw_lane(stage, lane, seed)
        if dr is None:
            continue
        n = _num(T.transcribe(dr.question), 1)
        em = E.emit(block, dr.question, E.guess_of(dr.answer), LS.DrawKey(stage, lane, seed))
        prime = sympy.isprime(n)
        assert em.outcome == (label if prime else "not_" + label), (seed, n, em.outcome)
        prop = f"{'IsField' if label == 'field' else 'IsDomain'} (ZMod {n})"
        assert (f"theorem t : {prop} := by" if prime else f"theorem t : ¬ {prop} := by") in em.body, em.body
        if not prime and label == "field":
            k = next(k for k in range(2, n) if sympy.gcd(k, n) > 1)
            assert f"show ({k} : ZMod {n}) ≠ 0" in em.body, em.body
        if not prime and label == "domain":
            a, b = next((a, b) for a in range(2, n) for b in range(2, n) if a * b % n == 0)
            assert f"(a := {a}) (b := {b})" in em.body, em.body
        checked += 1
    assert checked >= 75, checked
