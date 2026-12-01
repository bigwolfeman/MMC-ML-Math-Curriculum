"""Lean ops of the rounded-closure reader-gap lanes 44.6, 45.4, 49.1, 49.6 and 52.2 (Spec 03, W-READ2).

52.2 has no lane block yet: its answer copies the two leading coefficients the question writes (`none`, copy, §8 B-6
of `band-50-52-rounded-closure/rounded-closure-c.md`). Its op is kept for the generator fix (the 2026-11-06 none
plan): it kernel-checks every draw of seeds 1-400 (`ignored/spec03/w-read2/dev/d1`).

These five lanes write their object in prose with no `$...$` span, so until W-READ2 no reference read it (each
was `none` with the reason "reader gap"). Each op here takes the prose reference `eN` (`transcribe.read_prose`)
and checks the head the question writes, then reads the object from the parse, never a number by its position:

| op | stage | the reading it takes | statement |
|---|---|---|---|
| `complete_square_residual` | 44.6 | a bare `x²+(p)x+(q)` (`declare: prose=bare`) | `∀ x : ℝ, x ^ 2 + p * x + q = (x + p / 2) ^ 2 + ?1` |
| `linear_max_endpoint` | 45.4 | `f(t)=mt+(b) on [lo,hi]` (a function head with its domain) | §5.6 argset form: `IsGreatest (f '' D) ?1 ∧ {t ∈ D \\| f t = ?1} = {e}`, e the end the outcome names |
| `cx_mul` | 49.1 | `z=a+bi`, `w=c+di` (`declare: imaginary=yes`) | `(a + b * Complex.I : ℂ) * (c + d * Complex.I) = ⟨?1, ?2⟩` |
| `cx_rotate_i_scale` | 49.6 | `z=a+bi`, `k=…` (`declare: imaginary=yes`) | `k * (Complex.I * (a + b * Complex.I : ℂ)) = ⟨?1, ?2⟩` |
| `rational_sequence_limit` | 52.2 | `a_n=(pn+q)/(rn+s)` (`declare: prose=sequence`) | `Filter.Tendsto (fun n : ℕ => (p * (n : ℝ) + q) / (r * n + s)) Filter.atTop (nhds ?1)` |

A complex number is written as the question writes it, `a ± b * Complex.I` (11.18's form, `lean_geometry._cx_parts`),
and a complex answer is the pair `⟨re, im⟩` with 11.18's uniqueness proof (`_U_CX_NB`). 45.4's statement is the
STYLE §5.6 form of 65.3's `linear_max_icc` (`lean_analysis._register_argset`) in the question's letter `t`; its
answer names the end (`lo`, `hi`), not the point, so it is a pattern verdict (`$0@lo`, `$0@hi`): the op decides
the end from the sign of the slope and refuses a guess that names the other (`verdict_disagrees`). Every op
computes its value from the question's object and refuses a guess that names another (`value_disagrees`).
"""
from __future__ import annotations

from fractions import Fraction

from olympiad_data.tool_records.ops import transcribe as TR
from olympiad_data.tool_records.ops.lean import (
    ATOM,
    LANE_TYPED,
    NO_BINDERS,
    REL,
    LeanBuilt,
    LeanOpError,
    Term,
    _h,
    _Hole,
    _lean_op,
    _one,
    _statement,
    binop,
    span_term,
)
from olympiad_data.tool_records.ops.lean_calculus import _polynomial, _prose
from olympiad_data.tool_records.ops.lean_closure_a import _disagree, _guess, _lit
from olympiad_data.tool_records.ops.lean_geometry import _U_CX_NB, _cx_value_parts
from olympiad_data.tool_records.ops.lean_proof import check_decided

_U_EQ_ALL = "  intro v1 h\n  linarith [h 0, t 0]"
_U_LIMIT = "  intro v1 h\n  exact tendsto_nhds_unique h t"
_U_ARGMAX = "  intro v1 h\n  exact (h _ rfl _ rfl).1.unique (t _ rfl _ rfl).1"


def _fraction(term) -> Fraction:
    """A closed rational a parse writes (a domain end, a coefficient)."""
    import sympy

    v = sympy.sympify(term.value)
    if not v.is_Rational:
        raise LeanOpError("op_arg_type", f"{term.python()!r} is not a rational number")
    return Fraction(int(v.p), int(v.q))


def _coefficients(op: str, atom, degree: int) -> list:
    """The coefficients of a prose polynomial of exactly `degree` in its head's variable, highest first."""
    var, poly = _polynomial(op, atom)
    if poly.degree() != degree:
        raise LeanOpError("op_arg_type", f"{op}: {atom.text!r} has degree {poly.degree()} in {var}, not {degree}")
    return [Fraction(str(c)) for c in poly.all_coeffs()]


# ---------------------------------------------------------------- 44.6: complete the square

def _linear_coefficient_node(op: str, atom):
    """The coefficient node of the middle term of `x² + (p)x + (q)` written in that order: the statement writes
    the question's own p in the completed square `(x + p / 2) ^ 2`."""
    n = atom._node()
    shape = n.kind == "add" and n.args[0].kind == "add"
    if shape:
        sq, lin = n.args[0].args
        shape = (sq.kind == "pow" and sq.args[0].kind == "sym" and sq.args[1].kind == "int"
                 and sq.args[1].text == "2" and lin.kind == "mul" and lin.args[1].kind == "sym"
                 and lin.args[1].text == atom.variable == sq.args[0].text)
    if not shape:
        raise LeanOpError("op_arg_type", f"{op}: {atom.text!r} is not written x² + (p)x + (q)")
    return n.args[0].args[1].args[0]


@_lean_op("complete_square_residual", ("e",), LANE_TYPED, "ℝ",
          "the residual constant r of completing the square, x² + p x + q = (x + p/2)² + r, r = q − p²/4: the "
          "identity for every x by `ring` (`u`: both sides at x = 0, `linarith`) (question words: complete the "
          "square and give the residual constant, Given x²+(p)x+(q)); ref: the bare prose expression "
          "(`declare: prose=bare`, W-READ2)")
def _complete_square_residual(args, value):
    op = "complete_square_residual"
    e = _prose(op, args[0], "bare")
    one, p, q = _coefficients(op, e, 2)
    if one != 1:
        raise LeanOpError("op_arg_type", f"{op}: {e.text!r} is not monic")
    coef = _linear_coefficient_node(op, e)
    _disagree(op, [q - p * p / 4], _guess(op, value, 1))
    x = e.variable
    centre = binop(Term(x, ATOM), "+", binop(span_term(TR.Term(coef)), "/", Term("2", ATOM)))
    st = _statement("value", "eq", NO_BINDERS,
                    (f"∀ {x} : ℝ, {span_term(e).text} = ({centre.text}) ^ 2 + ", _h(1)), _one(value), "ℝ")
    return LeanBuilt(st, (f"intro {x}", "ring"), uniqueness_proof=_U_EQ_ALL)


# ---------------------------------------------------------------- 45.4: the maximum of a linear f on [lo, hi]

_LO, _HI = "$0@lo", "$0@hi"


@_lean_op("linear_max_endpoint", ("e",), LANE_TYPED, "ℝ",
          "the maximum of a linear f(t) = m t + b on [lo, hi] is at the end the slope points to (hi for m > 0, lo "
          "for m < 0): STYLE §5.6's `IsGreatest (f '' D) v ∧ {t ∈ D | f t = v} = {e}` with f and D bound (each is "
          "used twice), proved as 65.3's `linear_max_icc` (`subst`, the end as witness, `linarith`) in the "
          "question's letter t; the other end refuted by the uniqueness of the maximum (question words: maximize "
          "the linear f on the interval, report value and endpoint, f(t)=mt+(b) on [lo,hi]); ref: the prose "
          "function head with its domain (W-READ2)", kind="verdict")
def _linear_max_endpoint(args, outcome, value):
    op = "linear_max_endpoint"
    f = _prose(op, args[0], "function")
    if len(f.domain) != 2:
        raise LeanOpError("op_arg_type", f"{op}: {f.ref} states no domain `on [lo,hi]`")
    m, b = _coefficients(op, f, 1)
    lo, hi = (_fraction(d) for d in f.domain)
    if not lo < hi:
        raise LeanOpError("op_arg_type", f"{op}: the domain [{lo}, {hi}] needs lo < hi")
    check_decided(op, outcome, _HI if m > 0 else _LO, (_LO, _HI), f"slope {m}")
    _disagree(op, [m * (hi if m > 0 else lo) + b], _guess(op, value, 1))
    t, name = f.variable, f.name
    ends = [span_term(d) for d in f.domain]
    binders = (NO_BINDERS.data(name, "ℝ → ℝ").hyp(Term(f"{name} = fun {t} : ℝ => {span_term(f).text}", REL))
               .data("D", "Set ℝ").hyp(Term(f"D = Set.Icc {ends[0].arg()} {ends[1].arg()}", REL)))

    def stated(kind, vals):
        point = ends[0] if kind == _LO else ends[1]
        return _statement("value", "IsGreatest", binders,
                          (f"IsGreatest ({name} '' D) ", _Hole(1, True), f" ∧ {{{t} ∈ D | {name} {t} = ", _h(1),
                           f"}} = {{{point.text}}}"), vals, "ℝ")

    point = ends[0] if outcome == _LO else ends[1]
    proof = ("subst h1 h2", f"refine ⟨⟨⟨{point.text}, by norm_num, by norm_num⟩, ?_⟩, ?_⟩",
             f"· rintro _ ⟨{t}, ⟨h3, h4⟩, rfl⟩", "  linarith", f"· ext {t}",
             "  simp only [Set.mem_setOf_eq, Set.mem_Icc, Set.mem_singleton_iff]", "  constructor",
             "  · rintro ⟨⟨h5, h6⟩, h7⟩", "    linarith", "  · rintro rfl", "    norm_num")
    other = _HI if outcome == _LO else _LO
    refute = ("rintro ⟨v1, h⟩", "obtain ⟨h3, h4⟩ := h _ rfl _ rfl", "obtain ⟨h5, h6⟩ := t _ rfl _ rfl",
              "rw [h3.unique h5] at h4", "have h7 := h4.symm.trans h6", "norm_num at h7")
    return LeanBuilt(stated(outcome, value), proof, uniqueness_proof=_U_ARGMAX,
                     others=((other, stated(other, _one(value))),), refutes=((other, refute),))


# ---------------------------------------------------------------- 49.1, 49.6: complex numbers written a ± bi

def _cartesian(op: str, atom, name: str) -> tuple:
    """(re, im, Lean text) of a prose value `name=a±bi` read with the declared imaginary unit, written as the
    question writes it: `-4 - 3 * Complex.I` for `−4−3i`, `0 + 1 * Complex.I` for `0+1i`."""
    a = _prose(op, atom, "value", name)
    n = a._node()
    ok = n.kind in ("add", "sub") and len(n.args) == 2
    if ok:
        re_node, im_node = n.args
        re_neg = re_node.kind == "neg"
        re_int = re_node.args[0] if re_neg else re_node
        ok = (re_int.kind == "int" and im_node.kind == "mul" and im_node.args[0].kind == "int"
              and im_node.args[1].kind == "const" and im_node.args[1].text == "I")
    if not ok:
        raise LeanOpError("op_arg_type", f"{op}: {a.ref} {a.text!r} is not a complex number a ± bi")
    re_ = -int(re_int.text) if re_neg else int(re_int.text)
    mag = int(im_node.args[0].text)
    sign = "+" if n.kind == "add" else "-"
    return Fraction(re_), Fraction(mag if sign == "+" else -mag), f"{re_} {sign} {mag} * Complex.I"


def _complex_value(op: str, statement_head: str, want: tuple, value) -> LeanBuilt:
    _disagree(op, list(want), _guess(op, value, 2))
    st = _statement("value", "eq", NO_BINDERS, (statement_head, *_cx_value_parts(None)), _one(value), "ℝ ; ℝ")
    return LeanBuilt(st, ("norm_num [Complex.ext_iff]",), uniqueness_proof=_U_CX_NB)


@_lean_op("cx_mul", ("e", "e"), LANE_TYPED, "ℝ ; ℝ",
          "the product z·w of two complex numbers a + b i and c + d i is (ac − bd) + (ad + bc) i, the pair of its "
          "real and imaginary parts by `norm_num [Complex.ext_iff]` (question words: multiply z by the unit w, "
          "z=a+bi, w=c+di); refs: the prose values `z=`, `w=` (`declare: imaginary=yes`, W-READ2)")
def _cx_mul(args, value):
    op = "cx_mul"
    a, b, z = _cartesian(op, args[0], "z")
    c, d, w = _cartesian(op, args[1], "w")
    return _complex_value(op, f"({z} : ℂ) * ({w}) = ", (a * c - b * d, a * d + b * c), value)


@_lean_op("cx_rotate_i_scale", ("e", "e"), LANE_TYPED, "ℝ ; ℝ",
          "rotate z = a + b i by the factor i, then scale by the real k: k·(i·z) = −kb + ka i, the pair of its "
          "real and imaginary parts by `norm_num [Complex.ext_iff]` (11.18's `Complex.I * z` for the rotation; "
          "question words: rotate z by i, then scale by k); refs: the prose values `z=`, `k=` (`declare: "
          "imaginary=yes`, W-READ2)")
def _cx_rotate_i_scale(args, value):
    op = "cx_rotate_i_scale"
    a, b, z = _cartesian(op, args[0], "z")
    k = _prose(op, args[1], "value", "k")
    kv = _fraction(k)
    if kv.denominator != 1 or kv <= 0:
        raise LeanOpError("op_arg_type", f"{op}: k={k.text} is not a positive integer scale")
    return _complex_value(op, f"{int(kv)} * (Complex.I * ({z} : ℂ)) = ", (-kv * b, kv * a), value)


# ---------------------------------------------------------------- 52.2: the limit of (pn + q)/(rn + s)

def _linear_in(op: str, node, n: str) -> tuple:
    """(coefficient, constant, written) of a node written `c·n + d`, `n + d`, `c·n` or `n`, with c and d natural
    numerals as the question writes them: an unwritten coefficient is 1 (`written` False), an unwritten constant
    None."""
    const = None
    if node.kind == "add" and node.args[1].kind == "int":
        node, const = node.args[0], int(node.args[1].text)
    if node.kind == "mul" and node.args[0].kind == "int" and node.args[1].kind == "sym" and node.args[1].text == n:
        coef, written = int(node.args[0].text), True
    elif node.kind == "sym" and node.text == n:
        coef, written = 1, False
    else:
        raise LeanOpError("op_arg_type", f"{op}: a part of the sequence is not written c·{n} + d")
    if coef == 0:
        raise LeanOpError("op_arg_type", f"{op}: a coefficient of {n} is 0")
    return coef, const, written


def _linear_text(coef: int, const, written: bool, n: str) -> str:
    text = f"{coef} * {n}" if written else n
    return text if const is None else f"{text} + {const}"


@_lean_op("rational_sequence_limit", ("e",), LANE_TYPED, "ℝ",
          "the limit of a_n = (p n + q)/(r n + s) is p/r: divide both parts by n, the quotient of the limits "
          "(`tendsto_const_div_atTop_nhds_zero_nat`, `Filter.Tendsto.div`), equal to a_n for n > 0 by `field_simp` "
          "(`Filter.Tendsto.congr'`); `u` by `tendsto_nhds_unique` (question words: give the limit of the monotone "
          "bounded sequence, a_n=(pn+q)/(rn+s)); ref: the prose sequence head (`declare: prose=sequence`, W-READ2)")
def _rational_sequence_limit(args, value):
    op = "rational_sequence_limit"
    e = _prose(op, args[0], "sequence")
    n, node = e.variable, e._node()
    if node.kind != "div":
        raise LeanOpError("op_arg_type", f"{op}: {e.text!r} is not a quotient")
    p, q, pw = _linear_in(op, node.args[0], n)
    r, s, rw = _linear_in(op, node.args[1], n)
    if s is None:
        raise LeanOpError("op_arg_type", f"{op}: the denominator of {e.text!r} writes no constant s of r·{n} + s")
    _disagree(op, [Fraction(p, r)], _guess(op, value, 1))
    num = _linear_text(p, q, pw, f"({n} : ℝ)")
    den = _linear_text(r, s, rw, n)
    num = f"({num})" if q is not None else num
    body = f"fun {n} : ℕ => {num} / ({den})"
    st = _statement("value", "eq", NO_BINDERS, (f"Filter.Tendsto ({body}) Filter.atTop (nhds ", _Hole(1, True), ")"),
                    _one(value), "ℝ")
    over = lambda c, d: (_lit(c) if d is None else f"({_lit(c)} + {d} / ({n} : ℝ))")  # noqa: E731
    lim = lambda c, d: (_lit(c) if d is None else f"({_lit(c)} + 0)")  # noqa: E731
    part = lambda d: ("tendsto_const_nhds" if d is None  # noqa: E731
                      else f"(tendsto_const_nhds.add (tendsto_const_div_atTop_nhds_zero_nat {d}))")
    target = f"{lim(p, q)} / {lim(r, s)}"
    proof = (f"have h1 : Filter.Tendsto (fun {n} : ℕ => {over(p, q)} / {over(r, s)}) Filter.atTop (nhds ({target})) :=",
             f"  {part(q)}.div {part(s)} (by norm_num)",
             f"rw [show ({target} : ℝ) = {_one(value)[0].text} by norm_num] at h1",
             "refine h1.congr' ?_", f"filter_upwards [Filter.eventually_gt_atTop 0] with {n} h2",
             f"have h3 : ({n} : ℝ) ≠ 0 := by positivity", "field_simp")
    return LeanBuilt(st, proof, uniqueness_proof=_U_LIMIT)
