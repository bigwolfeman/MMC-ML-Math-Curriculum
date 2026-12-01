"""W-VB72: the Lean op lanes of the band-72 and band-73 sibling stages and the ops of `ops/lean_breadth_a.py`.

The AFTER admission kernel-checks every admitted body on the 3070. This file pins, without the kernel:

- on every draw of seeds 1-400, each lane builds the record of the DSL guess, and the generator's answer equals the
  answer an oracle computes by another route: the oracle reads the generator's instance data (`cert_payload`,
  never the question) and computes with sympy or `Fraction`, not with the op's parse;
- each value op refuses a guess that is not its value (`value_disagrees`), and each verdict op refuses every other
  outcome of its lane (`verdict_disagrees`);
- each op refuses an instance its statement does not describe (`op_arg_type`) before it writes a statement;
- the statements write the question's own object (the slope inside `|…|`, the polynomial in place, `Complex.I`);
- `fixtures/lean_breadth_a_pins.json` pins one real draw per (op line, outcome): its body, the theorems checked beside
  it and its weighted spans, byte for byte (`ignored/spec03/w-vb72/tools/mkpins.py` writes it; the AFTER admission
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

from olympiad_data.tool_records import emit as E
from olympiad_data.tool_records import family as F
from olympiad_data.tool_records import lane_spec as LS
from olympiad_data.tool_records.ops import lean as LL
from olympiad_data.tool_records.ops import transcribe as T

FILE = "band-72-75-breadth/verified-goal-72-75.md"
STAGES = ("72.12", "72.15", "72.16", "72.17", "72.18", "72.19", "72.20", "73.10", "73.14")
PINS = json.loads((Path(__file__).parent / "fixtures" / "lean_breadth_a_pins.json").read_text())
MINE = sorted(n for n, o in LL.LEAN_OPS.items() if o.build.__module__.endswith("lean_breadth_a"))
X = sympy.Symbol("x")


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


def _data(drawer, stage, seed) -> dict:
    """The generator's one check record (`cert_payload`, base64 JSON), drawn as the training path draws."""
    from olympiad_data.datasets.sample_draw import draw_sample

    problem, _ = draw_sample(drawer.generator(stage, 0), drawer._spin, stage=stage, difficulty=1.0, sample_seed=seed)
    payload = problem.cert_payload
    assert payload.startswith("b64:"), payload
    checks = json.loads(base64.b64decode(payload[4:]))["checks"]
    return checks[-1] if stage != "72.20" else next(c for c in checks if c["op"] == "evt_gate")


def _q(pair) -> sympy.Rational:
    return sympy.Rational(pair[0], pair[1])


def _num(v) -> str:
    v = sympy.Rational(v)
    s = str(v.p) if v.q == 1 else f"{v.p}/{v.q}"
    return s.replace("-", "−")


def _poly(coeffs) -> sympy.Expr:
    return sum(sympy.Rational(c) * X ** k for k, c in enumerate(coeffs))


def _oracle(stage: str, d: dict) -> str:
    """The DSL answer from the instance data, by another route than the op."""
    if stage == "72.12":  # a two-sided limit exists iff the one-sided ones agree; continuous iff it is the value
        left, right, value = _q(d["left"]), _q(d["right"]), _q(d["value"])
        return "jump" if left != right else "continuous" if value == left else "removable"
    if stage == "72.15":  # sympy's real solutions of f(x) = t on [lo, hi], against the sign test of f − t at the ends
        f, lo, hi, t = _poly(d["f_poly"]), _q(d["lo"]), _q(d["hi"]), _q(d["target"])
        ends = ((f - t).subs(X, lo), (f - t).subs(X, hi))
        return "IVT_ok" if ends[0] * ends[1] <= 0 else "IVT_na"
    if stage in ("72.16", "72.20"):  # sympy's extrema over the closed interval
        f, iv = _poly(d["f_poly"]), sympy.Interval(_q(d["lo"]), _q(d["hi"]))
        return f"min={_num(sympy.minimum(f, X, iv))}, max={_num(sympy.maximum(f, X, iv))}"
    if stage == "72.17":
        return f"delta={_num(_q(d['eps']) / abs(_q(d['slope'])))}"
    if stage == "72.18":  # sympy's limits of the difference quotients from each side
        p, q, a = _poly(d["p"]), _poly(d["q"]), sympy.Integer(d["a"])
        if p.subs(X, a) != q.subs(X, a):
            return "discontinuous"
        h = sympy.Symbol("h")
        left = sympy.limit((p.subs(X, a + h) - p.subs(X, a)) / h, h, 0, "-")
        right = sympy.limit((q.subs(X, a + h) - q.subs(X, a)) / h, h, 0, "+")
        return "continuous_not_differentiable" if left != right else f"differentiable, f′(a)={_num(left)}"
    if stage == "72.19":  # the partition's own cells and the rule's sample point
        f, pts = _poly(d["f_poly"]), [_q(p) for p in d["partition"]]
        pick = {"left": lambda a, b: a, "right": lambda a, b: b, "mid": lambda a, b: (a + b) / 2}[d["rule"]]
        return f"S={_num(sum(f.subs(X, pick(a, b)) * (b - a) for a, b in zip(pts, pts[1:])))}"
    if stage == "73.10":  # sympy's expansion of (a + b i)^n
        a, b, c, e = d["z"]
        w = sympy.expand((sympy.Rational(a, b) + sympy.I * sympy.Rational(c, e)) ** d["n"])
        re_, im = sympy.re(w), sympy.im(w)
        return f"z^{d['n']}={_num(re_)}{'+' if im >= 0 else '−'}{_num(abs(im))}i"
    if stage == "73.14":  # forced iff every coefficient is real (then conj is a ring map fixing p)
        return "conj_forced" if all(c[2] == 0 for c in d["coeffs"]) else "conj_not_forced"
    raise KeyError(stage)


@pytest.mark.parametrize("stage", STAGES)
def test_every_draw_builds_the_record_of_the_oracle_answer(drawer, fam, stage):
    for seed in range(1, 401):
        dr = drawer.draw_lane(stage, _lane(stage), seed)
        assert dr is not None, (stage, seed)
        want = _oracle(stage, _data(drawer, stage, seed))
        assert want == re.sub(r"(\d),(\d{3})", r"\1\2", dr.answer), (stage, seed, dr.question, want, dr.answer)
        built = _emit(fam, stage, seed, dr.question, E.guess_of(dr.answer))
        assert built.body.startswith("import Mathlib\ntheorem t"), built.body


def _wrong(guess: str) -> str:
    """The guess with its first number (a sign, digits, an optional `/q`) raised by 1, in lowest terms."""
    m = next(re.finditer(r"[−-]?\d+(?:/\d+)?", guess.split("=", 1)[-1]))
    off = len(guess) - len(guess.split("=", 1)[-1])
    v = Fraction(m.group().replace("−", "-")) + 1
    text = (str(v.numerator) if v.denominator == 1 else f"{v.numerator}/{v.denominator}").replace("-", "−")
    return guess[:off + m.start()] + text + guess[off + m.end():]


@pytest.mark.parametrize("stage", ("72.16", "72.17", "72.19", "72.20", "73.10"))
def test_a_value_op_refuses_a_guess_that_is_not_its_value(drawer, fam, stage):
    for seed in range(1, 41):
        dr = drawer.draw_lane(stage, _lane(stage), seed)
        with pytest.raises(E.EmitError) as exc:
            _emit(fam, stage, seed, dr.question, _wrong(E.guess_of(dr.answer)))
        assert exc.value.code == "value_disagrees", (stage, seed, exc.value.detail)


_OUTCOMES = {"72.12": ("continuous", "removable", "jump"), "72.15": ("IVT_ok", "IVT_na"),
             "72.18": ("discontinuous", "continuous_not_differentiable", "differentiable, f′(a)=0"),
             "73.14": ("conj_forced", "conj_not_forced")}


@pytest.mark.parametrize("stage", sorted(_OUTCOMES))
def test_a_verdict_op_refuses_every_other_outcome(drawer, fam, stage):
    seen = set()
    for seed in range(1, 61):
        dr = drawer.draw_lane(stage, _lane(stage), seed)
        own = dr.answer.split(",")[0]
        seen.add(own)
        for other in _OUTCOMES[stage]:
            if other.split(",")[0] == own:
                continue
            with pytest.raises(E.EmitError) as exc:
                _emit(fam, stage, seed, dr.question, other)
            assert exc.value.code == "verdict_disagrees", (stage, seed, other, exc.value.detail)
    assert seen == {o.split(",")[0] for o in _OUTCOMES[stage]}, seen


def test_the_72_18_op_refuses_a_wrong_derivative(drawer, fam):
    n = 0
    for seed in range(1, 120):
        dr = drawer.draw_lane("72.18", _lane("72.18"), seed)
        if not dr.answer.startswith("differentiable"):
            continue
        with pytest.raises(E.EmitError) as exc:
            _emit(fam, "72.18", seed, dr.question, _wrong(E.guess_of(dr.answer)))
        assert exc.value.code == "value_disagrees", (seed, exc.value.detail)
        n += 1
    assert n >= 10


def _build(op, question, refs, guess, outcome=None, **decl):
    atoms = T.transcribe(question, **decl)
    args = [atoms.ref(r) for r in refs]
    d = LL.LEAN_OPS[op]
    lits = [LL.Lit(g.replace("−", "-")) for g in guess]
    return d.build(args, outcome, lits) if d.kind == "verdict" else d.build(args, lits)


@pytest.mark.parametrize("op,question,refs,decl,outcome,guess,match", [
    ("point_continuity_class", "A function has lim_(x→a⁻)f=1, lim_(x→a⁺)f=1, and f(b)=1.", ["e1", "e2", "e3"], {},
     "continuous", [], "f\\(a\\)"),
    ("point_continuity_class", "A function has lim_(x→a⁻)f=1, lim_(x→a⁺)f=1, and g(x)=x²+1.", ["e1", "e2", "e3"], {},
     "continuous", [], "rational"),
    ("uniform_lipschitz_delta", "Slope m=0. For eps=1/2, find delta.", ["e1", "n2", "n3"], {}, None, ["1"],
     "non-zero"),
    ("uniform_lipschitz_delta", "Slope k=2. For eps=1/2, find delta.", ["e1", "n2", "n3"], {}, None, ["1/4"],
     "slope m"),
    ("ivt_guarantee", "Let f(x)=1+3x. On [0,-3], decide f(x)=-1.", ["e1", "e2", "n3", "n4"], {}, "IVT_ok", [],
     "a < b"),
    ("ivt_guarantee", "Let f(x)=1+3x. On [-3,0], decide g(x)=-1.", ["e1", "e2", "n3", "n4"], {}, "IVT_ok", [],
     "equation"),
    ("ivt_guarantee", "Let f(x)=1+3x+x⁴. On [-3,0], decide f(x)=-1.", ["e1", "e2", "n4", "n5"], {}, "IVT_ok", [],
     "degree"),
    ("poly_extrema_icc", "Let f(x)=1+3x. Find min f and max f.", ["e1"], {}, None, ["1", "2"], "domain"),
    ("poly_extrema_icc", "Let f(x)=−3+(−3)x+1x³ on [2,-2]. Find min f and max f.", ["e1"], {}, None, ["-5", "-1"],
     "a < b"),
    ("poly_extrema_icc", "Let f(x)=x+(−2)x³ on [0,1]. Find min f and max f.", ["e1"], {}, None, ["-1", "1"],
     "irrational"),
    ("riemann_sum_left", "Using the left rule with 3 cells on [2,-1], compute S for f(x)=1+1x.", ["n1", "e1", "n2", "n3"],
     {}, None, ["0"], "partition"),
    ("riemann_sum_left_qb", "Using the left rule with 3 cells on [-2,1/1], compute S for f(x)=2x².",
     ["n1", "e1", "n2", "n3", "n4"], {}, None, ["0"], "denominator"),
    ("piecewise_diff_class", "f=p on x<a and f=q on x≥a, with p(x)=1+2x, q(x)=1+2x, b=1.", ["e2", "e3", "e4"], {},
     "differentiable, f′(a)=$0", ["2"], "one instance"),
    ("complex_power", "Let z=-3-1i. Find z^1.", ["e1", "n3"], {"imaginary": True}, None, ["-3", "-1"], "power"),
    ("complex_power", "Let w=-3-1i. Find z^2.", ["e1", "n3"], {"imaginary": True}, None, ["8", "6"], "'z'"),
    ("conjugate_root_forced", "Let p(x)=-4+0i+(0+0i)x+(1+0i)x^2, with root r=2+0i.", ["e1", "e2"], {"imaginary": True},
     "conj_forced", [], "non-real root"),  # x² − 4 at the real root 2: a root, but not a non-real one
    ("conjugate_root_forced", "Let p(x)=1+0i+(0+0i)x+(1+0i)x^2, with root r=0+2i.", ["e1", "e2"], {"imaginary": True},
     "conj_forced", [], "non-real root"),
])
def test_an_op_refuses_an_instance_its_statement_does_not_describe(op, question, refs, decl, outcome, guess, match):
    with pytest.raises((LL.LeanOpError, T.Unreadable)) as exc:
        _build(op, question, refs, guess, outcome, **decl)
    if isinstance(exc.value, LL.LeanOpError):
        assert exc.value.code == "op_arg_type", exc.value
        assert re.search(match, str(exc.value)), exc.value


def test_the_conjugate_op_decides_only_the_instances_its_labels_describe():
    # x² + i x + 1 at r = i is −1: r is no root, so the question is not an instance
    q = "Let p(x)=1+0i+(0+1i)x+(1+0i)x^2, with root r=0+1i."
    with pytest.raises(LL.LeanOpError) as exc:
        _build("conjugate_root_forced", q, ["e1", "e2"], [], "conj_forced", imaginary=True)
    assert exc.value.code == "op_arg_type"
    # i(x² + 1): non-real coefficients, and the conjugate −i of the root i is a root too: neither statement holds
    q = "Let p(x)=0+1i+(0+0i)x+(0+1i)x^2, with root r=0+1i."
    with pytest.raises(LL.LeanOpError) as exc:
        _build("conjugate_root_forced", q, ["e1", "e2"], [], "conj_not_forced", imaginary=True)
    assert exc.value.code == "verdict_undecided"
    # x² − i x = x(x − i): conj(i) = −i is no root, so the op decides conj_not_forced and refuses the other label
    q = "Let p(x)=0+0i+(0−1i)x+(1+0i)x^2, with root r=0+1i."
    with pytest.raises(LL.LeanOpError) as exc:
        _build("conjugate_root_forced", q, ["e1", "e2"], [], "conj_forced", imaginary=True)
    assert exc.value.code == "verdict_disagrees"


def test_the_statements_write_the_question_s_own_object():
    st = _build("uniform_lipschitz_delta", "with slope m=-4. For eps=1/64, find the largest delta>0.",
                ["e1", "n2", "n3"], ["1/256"]).statement
    assert "|f x - f y| = |-4| * |x - y|" in st.signature and "< 1 / 64}" in st.signature
    st = _build("riemann_sum_mid", "Using the mid rule with 4 cells on [2,6], compute S for f(x)=2+(−2)x+1x².",
                ["n1", "e1", "n2", "n3"], ["45"]).statement
    assert "(fun x : ℝ => 2 + -2 * x + 1 * x ^ 2) (2 + (i + 1 / 2) * ((6 - 2) / 4))" in st.signature
    built = _build("conjugate_root_forced", "Let p(x)=61+0i+(12+0i)x+(1+0i)x^2, with root r=-6-5i.", ["e1", "e2"], [],
                   "conj_forced", imaginary=True)
    assert "fun x : ℂ => 61 + 0 * Complex.I + (12 + 0 * Complex.I) * x + (1 + 0 * Complex.I) * x ^ 2" in \
        built.statement.signature
    assert [o for o, _ in built.others] == ["conj_not_forced"]
    built = _build("poly_extrema_icc", "Let f(x)=−3+(−3)x+1x³ on [-2,2]. Find min f and max f.", ["e1"], ["-5", "-1"])
    assert "(D : Set ℝ) (h2 : D = Set.Icc (-2) 2)" in built.statement.signature
    assert "IsLeast (f '' D) (-5) ∧ IsGreatest (f '' D) (-1)" in built.statement.signature


def test_the_certificate_needs_a_completed_square_for_a_cubic_without_interior_zero():
    """−x³ + 3x + 18 = (3 − x)((x + 3/2)² + 15/4) on [−3, 3]: no Bernstein product of (x + 3) and (3 − x) of degree
    3 writes it with non-negative weights; the vertex of the cofactor gives the square."""
    built = _build("poly_extrema_icc", "Let f(x)=−1+3x+(−1)x³ on [-3,3]. Find min f and max f.", ["e1"],
                   ["-19", "17"])
    assert "mul_nonneg (sq_nonneg (x + 3 / 2)) (sub_nonneg.2 h4)" in "\n".join(built.proof)


def test_the_module_registers_its_ops():
    assert MINE == ["complex_power", "conjugate_root_forced", "ivt_guarantee", "piecewise_diff_class",
                    "point_continuity_class", "poly_extrema_icc", "riemann_sum_left", "riemann_sum_left_qb",
                    "riemann_sum_mid", "riemann_sum_mid_qb", "riemann_sum_right", "riemann_sum_right_qb",
                    "uniform_lipschitz_delta"]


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
        block = by["lean"]
        outcomes = set(LS.pattern_outcomes(block)) | set(block.label_outcomes())
        if outcomes:
            assert outcomes <= {p["outcome"] for p in PINS if (p["stage"], p["lane"]) == (stage, lane)}, (stage, lane)


def test_every_answer_mark_lies_in_the_statement():
    """The weighted spans of every pin sit in the theorem's signature line, never in the proof (R-1)."""
    for p in PINS:
        sig = next(ln for ln in p["body"].split("\n") if ln.startswith("theorem t"))
        assert p["spans"] and all(s in sig for s in p["spans"]), (p["stage"], p["spans"])
