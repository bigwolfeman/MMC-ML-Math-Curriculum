"""W-READ2: the Lean op lanes 44.6, 45.4, 49.1 and 49.6 and the ops of `ops/lean_closure_read.py`.

52.2 has no lane: its answer copies the two leading coefficients the question writes (`none`, copy, B-6 of
`band-50-52-rounded-closure/rounded-closure-c.md`). Its op `rational_sequence_limit` waits for the generator fix, and
is tested here through `transcribe` and the op directly, under the lane declaration it will take
(`declare: prose=sequence`).

The AFTER admission kernel-checks every admitted body on the 3070. This file pins, without the kernel:

- on every draw of seeds 1-400, each lane builds the record of the DSL guess, and the value its statement holds is
  the value an oracle computes by another route: the oracle reads the generator's instance data (`cert_payload`,
  never the question) and computes with `Fraction` or Python complex integers, not with the op's parse;
- each op refuses a guess that is not its value (`value_disagrees`), and 45.4's verdict op refuses the other end
  (`verdict_disagrees`);
- each op refuses an instance its statement does not describe (`op_arg_type`) before it writes a statement;
- the statement writes the question's own object: the 44.6 completed square holds the question's p, the 49.x
  numbers keep the sign between the parts, the 52.2 sequence keeps an unwritten coefficient 1 unwritten.
"""
from __future__ import annotations

import base64
import json
import re
from fractions import Fraction

import pytest
import sympy

from olympiad_data.tool_records import emit as E
from olympiad_data.tool_records import family as F
from olympiad_data.tool_records import lane_spec as LS
from olympiad_data.tool_records.ops import lean as LL
from olympiad_data.tool_records.ops import transcribe as T

FILES = {"44.6": "band-41-45-rounded-closure/rounded-closure-a.md", "45.4": "band-41-45-rounded-closure/rounded-closure-a.md",
         "49.1": "band-46-49-rounded-closure/rounded-closure-b.md", "49.6": "band-46-49-rounded-closure/rounded-closure-b.md"}
MINE = sorted(n for n, o in LL.LEAN_OPS.items() if o.build.__module__.endswith("lean_closure_read"))


@pytest.fixture(scope="module")
def fam():
    return F.load_family(sorted({F.TRACES / f for f in FILES.values()}))


@pytest.fixture(scope="module")
def drawer():
    from olympiad_data.tool_records.draw import Drawer

    return Drawer(1.0)


def _lane(stage):
    return f"rounded_closure_{stage.replace('.', '_')}"


def _block(fam, stage):
    block = fam.blocks[(stage, _lane(stage))]["lean"]
    assert block.is_op_lane
    return block


def _emit(fam, stage, seed, question, guess):
    return E.emit(_block(fam, stage), question, guess, LS.DrawKey(stage, _lane(stage), seed))


def _oracle(stage: str, data: dict) -> str:
    """The DSL guess from the generator's instance data, by another route than the op."""
    def num(v: Fraction) -> str:
        s = str(v.numerator) if v.denominator == 1 else f"{v.numerator}/{v.denominator}"
        return s.replace("-", "−")

    def cx(c: complex) -> str:
        re_, im = int(c.real), int(c.imag)
        return f"{num(Fraction(re_))}{'+' if im >= 0 else '−'}{abs(im)}i"

    if stage == "44.6":  # the vertex value: f(−p/2) by direct substitution
        p, q = Fraction(data["p"]), Fraction(data["q"])
        v = -p / 2
        return num(v * v + p * v + q)
    if stage == "45.4":  # the larger of the two end values, compared, not chosen by the slope
        m, b, lo, hi = data["m"], data["b"], data["lo"], data["hi"]
        f_lo, f_hi = m * lo + b, m * hi + b
        return f"{num(Fraction(max(f_lo, f_hi)))}@{'hi' if f_hi > f_lo else 'lo'}"
    if stage == "49.1":
        return cx(complex(data["a"], data["b"]) * complex(*data["w"]))
    if stage == "49.6":
        return cx(data["k"] * (1j * complex(data["a"], data["b"])))
    if stage == "52.2":  # sympy's limit of the generator's (p n + q)/(r n + t)
        n = sympy.Symbol("n", positive=True)
        lim = sympy.limit((data["p"] * n + data["q"]) / (data["r"] * n + data["t"]), n, sympy.oo)
        return num(Fraction(int(lim.p), int(lim.q)))
    raise KeyError(stage)


def _data(drawer, stage, seed) -> dict:
    """The generator's instance data of the draw (`cert_payload`, base64 JSON), drawn as the training path draws."""
    from olympiad_data.datasets.sample_draw import draw_sample

    problem, _ = draw_sample(drawer.generator(stage, 0), drawer._spin, stage=stage, difficulty=1.0, sample_seed=seed)
    payload = problem.cert_payload
    assert payload.startswith("b64:"), payload
    return json.loads(base64.b64decode(payload[4:]))


@pytest.mark.parametrize("stage", sorted(FILES))
def test_every_draw_builds_the_record_of_the_oracle_value(drawer, fam, stage):
    seen = 0
    for seed in range(1, 401):
        dr = drawer.draw_lane(stage, _lane(stage), seed)
        assert dr is not None, (stage, seed)
        guess = E.guess_of(dr.answer)
        want = _oracle(stage, _data(drawer, stage, seed))
        assert E.guess_of(want) == guess, (stage, seed, dr.question, want, dr.answer)
        built = _emit(fam, stage, seed, dr.question, guess)
        assert built.body.startswith("import Mathlib\ntheorem t"), built.body
        seen += 1
    assert seen == 400


def _wrong(guess: str) -> str:
    """The guess with its first number (a sign, digits, an optional `/q`) raised by 1, in lowest terms."""
    m = next(re.finditer(r"[−-]?\d+(?:/\d+)?", guess))
    v = Fraction(m.group().replace("−", "-")) + 1
    text = (str(v.numerator) if v.denominator == 1 else f"{v.numerator}/{v.denominator}").replace("-", "−")
    return guess[:m.start()] + text + guess[m.end():]


@pytest.mark.parametrize("stage,seeds", [("44.6", range(1, 21)), ("45.4", range(1, 21)), ("49.1", range(1, 21)),
                                         ("49.6", range(1, 21))])
def test_an_op_refuses_a_guess_that_is_not_its_value(drawer, fam, stage, seeds):
    for seed in seeds:
        dr = drawer.draw_lane(stage, _lane(stage), seed)
        with pytest.raises(E.EmitError) as exc:
            _emit(fam, stage, seed, dr.question, _wrong(E.guess_of(dr.answer)))
        assert exc.value.code == "value_disagrees", (stage, seed, exc.value.detail)


def test_the_52_2_op_builds_every_draw_and_refuses_another_value(drawer):
    """52.2 (no lane yet, copy): on every draw of seeds 1-400 the op states sympy's limit of the generator's
    sequence, and refuses that value plus one."""
    for seed in range(1, 401):
        dr = drawer.draw("52.2", seed)
        want = E.guess_of(_oracle("52.2", _data(drawer, "52.2", seed)))
        assert want == E.guess_of(dr.answer), (seed, dr.question)
        built = _build("rational_sequence_limit", dr.question, ["e1"], [want], prose={"sequence"})
        assert built.statement.holes == (want,), built
        with pytest.raises(LL.LeanOpError) as exc:
            _build("rational_sequence_limit", dr.question, ["e1"], [_wrong(want)], prose={"sequence"})
        assert exc.value.code == "value_disagrees", (seed, exc.value)


def test_the_45_4_op_refuses_the_other_end(drawer, fam):
    ends = set()
    for seed in range(1, 41):
        dr = drawer.draw_lane("45.4", _lane("45.4"), seed)
        guess = E.guess_of(dr.answer)
        value, end = guess.split("@")
        ends.add(end)
        with pytest.raises(E.EmitError) as exc:
            _emit(fam, "45.4", seed, dr.question, f"{value}@{'lo' if end == 'hi' else 'hi'}")
        assert exc.value.code == "verdict_disagrees", (seed, exc.value.detail)
    assert ends == {"lo", "hi"}


def _build(op, question, refs, guess, outcome=None, **decl):
    atoms = T.transcribe(question, **decl)
    args = [atoms.ref(r) for r in refs]
    d = LL.LEAN_OPS[op]
    lits = [LL.Lit(g.replace("−", "-")) for g in guess]
    return d.build(args, outcome, lits) if d.kind == "verdict" else d.build(args, lits)


@pytest.mark.parametrize("op,question,refs,decl,outcome,guess,match", [
    ("complete_square_residual", "Complete the square. Given x²+(4)x²+(1).", ["e1"], {"prose": {"bare"}}, None,
     ["1"], "monic"),
    ("complete_square_residual", "Complete the square. Given x²+(3).", ["e1"], {"prose": {"bare"}}, None, ["3"],
     "written x² \\+ \\(p\\)x"),
    ("complete_square_residual", "Complete the square. Given x³+(1)x+(2).", ["e1"], {"prose": {"bare"}}, None, ["2"],
     "degree"),
    ("linear_max_endpoint", "Maximize. Inputs: f(t)=−3t+(4).", ["e1"], {}, "$0@lo", ["4"], "domain"),
    ("linear_max_endpoint", "Maximize. Inputs: f(t)=t²+(4) on [0,1].", ["e1"], {}, "$0@hi", ["5"], "degree"),
    ("linear_max_endpoint", "Maximize. Inputs: f(t)=2t+(4) on [3,1].", ["e1"], {}, "$0@hi", ["10"], "lo < hi"),
    ("cx_mul", "Multiply. Inputs: z=−4+3i, w=2.", ["e1", "e2"], {"imaginary": True}, None, ["−8", "6"], "a ± bi"),
    ("cx_mul", "Multiply. Inputs: z=−4+3i·2, w=0+1i.", ["e1", "e2"], {"imaginary": True}, None, ["−6", "−4"], "a ± bi|"),
    ("cx_rotate_i_scale", "Rotate. Inputs: z=−4+3i; rotate by i, then scale by k=1/2.", ["e1", "e2"],
     {"imaginary": True}, None, ["−3/2", "−2"], "positive integer"),
    ("rational_sequence_limit", "Limit. With a_n=(3n+4)/(2n).", ["e1"], {"prose": {"sequence"}}, None, ["3/2"],
     "constant"),
    ("rational_sequence_limit", "Limit. With a_n=(3n²+4)/(2n+1).", ["e1"], {"prose": {"sequence"}}, None, ["3/2"],
     "c·n"),
    ("rational_sequence_limit", "Limit. With a_n=3n+4.", ["e1"], {"prose": {"sequence"}}, None, ["3"], "quotient"),
    ("rational_sequence_limit", "Limit. With a_n=(3n+4)/(0n+2).", ["e1"], {"prose": {"sequence"}}, None, ["3"],
     "is 0"),
])
def test_an_op_refuses_an_instance_its_statement_does_not_describe(op, question, refs, decl, outcome, guess, match):
    with pytest.raises((LL.LeanOpError, T.Unreadable)) as exc:
        _build(op, question, refs, guess, outcome, **decl)
    if isinstance(exc.value, LL.LeanOpError):
        assert exc.value.code == "op_arg_type", exc.value
        assert re.search(match, str(exc.value)), exc.value


def test_an_op_refuses_a_reference_with_the_wrong_head():
    with pytest.raises(LL.LeanOpError) as exc:  # a function head where 44.6 needs a bare expression
        _build("complete_square_residual", "Given p(x)=x²+(1)x+(2).", ["e1"], ["2"], prose={"bare"})
    assert exc.value.code == "op_arg_type"
    with pytest.raises(LL.LeanOpError) as exc:  # w where z is named
        _build("cx_mul", "Inputs: w=1+2i, z=3+4i.", ["e1", "e2"], ["−5", "10"], imaginary=True)
    assert exc.value.code == "op_arg_type"


def test_the_statements_write_the_question_s_own_object():
    st = _build("complete_square_residual", "Given x²+(−4)x+(3).", ["e1"], ["−1"], prose={"bare"}).statement
    assert "(x + -4 / 2) ^ 2" in st.signature
    st = _build("cx_mul", "Inputs: z=−4−3i, w=0−1i.", ["e1", "e2"], ["−3", "4"], imaginary=True).statement
    assert "(-4 - 3 * Complex.I : ℂ) * (0 - 1 * Complex.I)" in st.signature
    st = _build("rational_sequence_limit", "With a_n=(n+1)/(2n+6).", ["e1"], ["1/2"], prose={"sequence"}).statement
    assert "fun n : ℕ => ((n : ℝ) + 1) / (2 * n + 6)" in st.signature
    built = _build("linear_max_endpoint", "Inputs: f(t)=2t+(1) on [−3,0].", ["e1"], ["1"], "$0@hi")
    assert "Set.Icc (-3) 0" in built.statement.signature and built.statement.signature.endswith("= {0} := by")
    assert [o for o, _ in built.others] == ["$0@lo"]


def test_the_module_registers_five_ops():
    assert MINE == ["complete_square_residual", "cx_mul", "cx_rotate_i_scale", "linear_max_endpoint",
                    "rational_sequence_limit"]


_DROPPED = {  # stage -> (the instance the `degenerate:` line names, what the answer is there)
    # 44.6: p = 0, where the residual is the stated q (a copy)
    "44.6": lambda d, answer: (d["p"] == 0, answer == str(d["q"]).replace("-", "−")),
    # 49.1, 49.6: z = 0, where the answer is 0
    "49.1": lambda d, answer: (d["a"] == d["b"] == 0, answer == "0+0i"),
    "49.6": lambda d, answer: (d["a"] == d["b"] == 0, answer == "0+0i"),
}


@pytest.mark.parametrize("stage", sorted(_DROPPED))
def test_a_degenerate_line_drops_exactly_the_draws_it_names(drawer, fam, stage):
    from olympiad_data.tool_records import admission as A

    block = _block(fam, stage)
    dropped = 0
    for seed in range(1, 401):
        dr = drawer.draw_lane(stage, _lane(stage), seed)
        named, degenerate_answer = _DROPPED[stage](_data(drawer, stage, seed), dr.answer)
        assert (A.predicate_hit(block, dr) is not None) == named, (stage, seed, dr.question)
        if named:
            assert degenerate_answer, (stage, seed, dr.answer)
            dropped += 1
    assert dropped > 0
