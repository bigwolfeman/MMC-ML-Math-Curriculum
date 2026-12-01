"""Sibling stages for bands 72 (Real Analysis II) and 73 (Complex Methods I).

See ``verified_goal_siblings_base`` for the framework and
``verified_goal_siblings_71`` for the pattern this module copies.

M71 (``traces/QUESTIONS-71-84.md``) found band 72-73 never ask for the
quantity their answer gives. All 18 old stages (72.1-72.10, 73.1-73.8) get a
sibling here; every TERM stage in these two bands has a labelled answer
(``S=``, ``w=``, ``z^n=``, ``side2=``, ...), so none qualifies for the
no-sibling exemption (a bare closed term with no label).

``test_wording_does_not_predict_the_verdict`` (D-16) keys on the question's
WORDS only (letter runs of 2+, numbers and notation stripped) -- brackets,
digits and superscripts carry no vote, so 72.3's ``S=[lo,hi]`` vs.
``S=(lo,hi)`` is one word-key regardless of which bracket prints, and a
printed term count (an extra ``x^2``) is not a word either. 72.13 and 72.14
are plain VERD for exactly this reason. Two stages needed a real fix, not a
shape choice:

* **72.2, 73.5 needed an accept filter.** The parent's ``f(a)
  undefined`` branch (``limit_vs_value``) adds the literal word
  "undefined" only when that branch fires, and only the ``removable``
  verdict can reach it -- a genuine word-level correlation, not a notation
  artefact. Fixed by forcing ``has_value`` True (drop that branch) and
  always stating left/right/value as three separate numbers so
  "continuous" is not its own sentence shape either. 73.5's mode filter
  (forced to "both") is not needed for D-16 (each mode's own word-bucket
  independently reaches 2+ classes) but is kept for a richer, always-two-
  predicate question.
* **73.14 (conj_pair_gate) had a real shortcut, not a wording defect.** The
  parent draws ``conj_forced`` only from a quadratic real-coefficient
  instance and ``conj_not_forced`` only from a linear non-real one -- two
  different DEGREES, not two different questions. No accept filter can
  produce the missing case (the parent's own instance space has no
  quadratic non-real-coefficient draw to select). This sibling instead
  supplies its own ``build``: draw a non-real root and a second root
  (its conjugate, or a swapped-in unrelated point) and multiply out
  ``(x-root)(x-s)`` to a quadratic every time, so both verdicts occur at
  the same degree and the term count carries no signal. The existing
  ``conj_pair_gate`` op re-derives ``conj_forced`` from the coefficients
  and refutes a mismatch, so this reuses the parent's certification code
  unchanged.

* **72.18 draws a NEW instance.** Its parent 72.8 draws 72.2's
  ``limit_vs_value`` instance, so a question-only 72.18 was 72.12 again (COV-C,
  2026-09-27). 72.18 now asks what 72.8's title names, differentiable implies
  continuous, over a piecewise quadratic (``piecewise_diff_class``).

Every other stage reuses the parent check(s) with no filter: their answer
field is a deterministic function of data already disclosed in the question,
traced down to the actual builder in ``verified_goal_breadth_c1.py`` in the
comment above each ``ask`` function below.
"""
from __future__ import annotations

import random
from fractions import Fraction
from typing import Optional, Sequence

from olympiad_data.generators.trace_notation import MINUS, num
from olympiad_data.generators.verified_goal_siblings_base import (
    LABEL_SEP, Ask, find_check, grp, rat, sibling,
)
from olympiad_data.generators.verified_goal_steps import renders
from olympiad_data.generators.verified_goal_steps_c1 import _derivative, _poly_txt, _poly_value_lines

__all__: list[str] = []


def _m(text: str) -> str:
    """Trace notation: every ASCII minus in a given becomes U+2212."""
    return text.replace("-", MINUS)


def _after(label: str, old: str) -> str:
    """The value after ``label=`` in an old answer (``N=53`` -> ``53``)."""
    head, sep, tail = old.partition(label + "=")
    if not sep:
        raise ValueError(f"old answer {old!r} has no {label}= field")
    return tail.split(",", 1)[0]


def _coefs(value) -> list[Fraction]:
    """A ``checks`` polynomial-coefficient list (bare int or ``[n, d]``) -> Fractions."""
    out = []
    for item in value:
        out.append(Fraction(item[0], item[1]) if isinstance(item, list) else Fraction(item))
    return out


def _frac4(z4) -> tuple[Fraction, Fraction]:
    """A ``[re_n, re_d, im_n, im_d]`` Gaussian rational -> (Fraction, Fraction)."""
    return Fraction(z4[0], z4[1]), Fraction(z4[2], z4[3])


def cx(re, im) -> str:
    """Canonical complex notation: rational real/imaginary parts, U+2212 sign."""
    re, im = Fraction(re), Fraction(im)
    sign = "+" if im >= 0 else MINUS
    return f"{rat(re)}{sign}{rat(abs(im))}i"


def _cx_ascii(z4) -> str:
    """Question-literal complex notation: ASCII minus, as the old surfaces print it."""
    re, im = _frac4(z4)
    sign = "+" if im >= 0 else "-"
    return f"{re}{sign}{abs(im)}i"


def _gpoly_txt(coeffs4) -> str:
    """Ascending Gaussian-coefficient list -> ``c0+(c1)x+(c2)x^2`` (D-11: same
    notation as the question uses for the raw complex numbers, ``cx``)."""
    parts = []
    for power, coef4 in enumerate(coeffs4):
        re, im = _frac4(coef4)
        term = cx(re, im)
        if power > 0:
            term = f"({term})"
        suffix = "" if power == 0 else ("x" if power == 1 else f"x^{power}")
        parts.append(f"{term}{suffix}")
    return "+".join(parts)


def _surd_val(triple, d: int) -> str:
    """``[a, b, c]`` meaning ``(a+b*sqrt(d))/c`` -> canonical sibling notation."""
    a, b, c = triple
    if b == 0:
        return rat(Fraction(a, c))
    sign = "+" if b >= 0 else MINUS
    return f"({rat(a)}{sign}{rat(abs(b))}√{d})/{rat(c)}"


# ---------------------------------------------------------------------------
# Gaussian-arithmetic expression renderers (mirror the builder's OWN surface
# construction in verified_goal_breadth_c1.py so a question that shows this
# expression and the `rw:` line that restates it never drift into two
# notations, D-11). Only the shapes each stage's builder actually draws.
# ---------------------------------------------------------------------------


def _render_expr_73_1(expr) -> str:
    step0 = expr[0]
    if step0[0] == "mul":
        z1, z2 = _cx_ascii(step0[1]), _cx_ascii(step0[2])
        z3 = _cx_ascii(expr[1][2])
        return f"({z1})({z2})+({z3})"
    z1 = _cx_ascii(step0[1])
    z2 = _cx_ascii(expr[1][2])
    return f"conj({z1})/({z2})"


def _render_expr_73_4(expr) -> str:
    a, z = _cx_ascii(expr[0][1]), _cx_ascii(expr[0][2])
    b = _cx_ascii(expr[1][2])
    text = f"w=({a})z+({b}), z={z}"
    if len(expr) == 3:
        cc = _cx_ascii(expr[2][2])
        text += f", then *({cc})"
    return text


def _render_expr_73_8(expr) -> str:
    a, z = _cx_ascii(expr[0][1]), _cx_ascii(expr[0][2])
    b = _cx_ascii(expr[1][2])
    return f"w=({a})({z})+({b})"


# ---------------------------------------------------------------------------
# 72.11 beside 72.1: delta for the linear witness only (hidden choice: which
# of two computed deltas is the answer). The quadratic piece is disclosed as
# context, not asked (D-15 test never reads its "delta" output either).
# ---------------------------------------------------------------------------


def _accept_72_11(checks: Sequence[dict]) -> bool:
    # eps_delta_local_quadratic's delta is sometimes the tight witness and
    # sometimes tight/2 (still sufficient but non-canonical): drawing both
    # under the SAME disclosed (a, width, bound, eps_q) would let one exact
    # question map to two trace shapes for the (unasked) quadratic part.
    # Forcing the tight witness makes that part fully determined by what we
    # disclose, same as the linear part already is.
    q = find_check(checks, "eps_delta_local_quadratic")
    a = Fraction(*q["a"])
    width, bound, eps = Fraction(*q["local_width"]), Fraction(*q["local_bound"]), Fraction(*q["eps"])
    delta = Fraction(*q["delta"])
    if delta != min(width, eps / bound):
        return False
    # The linear answer delta=eps/|m| must not coincide with a number the
    # question prints (the quadratic piece's a, width, bound or eps, or the
    # linear eps and slope): such a draw lets the answer be copied from the
    # question (D-15). Measured by the test gate at 27/381 draws before this
    # guard; the guard reads input fields only.
    lin = find_check(checks, "eps_delta_linear")
    slope, eps_l = Fraction(*lin["slope"]), Fraction(*lin["eps"])
    answer = eps_l / abs(slope)
    return answer not in {a, width, bound, eps, eps_l, slope, abs(slope)}


@sibling(
    "72.11", "72.1", "VAL", accept=_accept_72_11,
    inputs={
        "eps_delta_linear": ("slope", "eps"),
        "eps_delta_local_quadratic": ("a", "local_width", "local_bound", "eps"),
    },
)
def _ask_72_11(checks: Sequence[dict], old: Optional[str]) -> Ask:
    lin = find_check(checks, "eps_delta_linear")
    quad = find_check(checks, "eps_delta_local_quadratic")
    slope, eps = Fraction(*lin["slope"]), Fraction(*lin["eps"])
    a = Fraction(*quad["a"])
    width, bound, eps_q = Fraction(*quad["local_width"]), Fraction(*quad["local_bound"]), Fraction(*quad["eps"])
    question = (
        f"A function satisfies |f(x)-f(a)|=|m||x-a| with slope m={slope}, and eps={eps}. "
        f"Find the largest delta>0 such that |x-a|<delta guarantees |f(x)-f(a)|<eps. "
        f"(A separate quadratic piece of f near a={a}, on width={width} with bound={bound} "
        f"and its own eps={eps_q}, is not asked here.)"
    )
    given = _m(f"linear slope={slope}, eps={eps}; quadratic a={a}, width={width}, bound={bound}, eps={eps_q}")
    return Ask(
        question=question, given=given, goal="δ(ε)",
        answer=f"delta={rat(Fraction(_after('delta', old)))}",
    )


# ---------------------------------------------------------------------------
# 72.12 beside 72.2: continuity classification asked.
# Forces f(a) always defined (accept), and always states left/right/value as
# three separate numbers (even when two coincide) so "continuous" is not a
# distinct sentence shape from "removable"/"jump".
# ---------------------------------------------------------------------------


def _accept_lvv(checks: Sequence[dict]) -> bool:
    return find_check(checks, "limit_vs_value").get("has_value") is True


_LVV_INPUTS = {"limit_vs_value": ("left", "right", "has_value", "value")}


@sibling("72.12", "72.2", "VERD", accept=_accept_lvv, inputs=_LVV_INPUTS)
def _ask_lvv(checks: Sequence[dict], old: Optional[str]) -> Ask:
    c = find_check(checks, "limit_vs_value")
    left, right, value = Fraction(*c["left"]), Fraction(*c["right"]), Fraction(*c["value"])
    question = (
        f"A function has lim_(x→a⁻)f={left}, lim_(x→a⁺)f={right}, and f(a)={value}. "
        f"Classify a as continuous, a removable discontinuity, or a jump discontinuity. "
        f"Answer continuous, removable, or jump."
    )
    given = _m(f"lim_(x→a⁻)f={left}, lim_(x→a⁺)f={right}, f(a)={value}")
    return Ask(question=question, given=given, goal="continuous∨removable∨jump", answer=old)


# ---------------------------------------------------------------------------
# 72.18 beside 72.8 (NEW instance): differentiable implies continuous.
#
# The first version shared 72.12's ask and 72.8's builder, which is 72.2's
# `limit_vs_value` draw with another verdict weight: one template, one task, 112/200
# identical questions (COV-C). 72.8 is titled "Differentiable Implies Continuous"
# ("|x| converse reject"), and its checks never take a derivative. This stage
# does: f is p left of a and q from a on (integer quadratics). The trace gates
# continuity first (∃f′(a) ⇒ lim f = f(a), the parent's theorem; a jump ends it
# as `discontinuous`) and only then compares the one-sided derivatives p′(a),
# q′(a): a corner is `continuous_not_differentiable` (the |x| converse), equal
# slopes give `differentiable` with f′(a). The three outcomes are drawn 1/3 each
# by constructing q from p; in the discontinuous lane the slopes match or not at
# random, so they carry no verdict. Op `piecewise_diff_class`, oracle in
# `_ops_siblings.py`.
# ---------------------------------------------------------------------------

_DIFF_CLASSES_72_18 = ("discontinuous", "continuous_not_differentiable", "differentiable")
# q's derived coefficients stay in [-9, 9]. Measured over the whole instance space
# (80,096 instances, 3 spins each) the longest record is 506 StarCoder2 tokens
# (466 SmolLM2), under the d512 ceiling.
_Q_BOUND_72_18 = 9
# Rejection cap for one draw; a hit means the ranges are wrong.
_MAX_DRAWS_72_18 = 1000


def _diff_answer(check: dict) -> str:
    if check["cls"] == "differentiable":
        return f"differentiable{LABEL_SEP}f′(a)={grp(check['deriv'])}"
    return str(check["cls"])


def _build_72_18(rng: random.Random) -> tuple[list[dict], str]:
    target = rng.choice(_DIFF_CLASSES_72_18)
    for _ in range(_MAX_DRAWS_72_18):
        a = rng.choice([-2, -1, 1, 2])
        p = [rng.randint(-3, 3) for _ in range(3)]
        p_a = p[0] + p[1] * a + p[2] * a * a
        dp_a = p[1] + 2 * p[2] * a
        slope_match = target == "differentiable" or (target == "discontinuous" and rng.random() < 0.5)
        dq_a = dp_a if slope_match else dp_a + rng.choice([-3, -2, -1, 1, 2, 3])
        q_a = p_a if target != "discontinuous" else p_a + rng.choice([-3, -2, -1, 1, 2, 3])
        q2 = rng.randint(-3, 3)
        q1 = dq_a - 2 * q2 * a
        q0 = q_a - q1 * a - q2 * a * a
        if max(abs(q0), abs(q1)) > _Q_BOUND_72_18 or p == [q0, q1, q2]:
            continue
        deriv = dp_a if target == "differentiable" else None
        # D-15: the answer's two-digit value must not be a number the question prints.
        if deriv is not None and abs(deriv) >= 10 and abs(deriv) in {abs(v) for v in (*p, q0, q1, q2, a)}:
            continue
        check = {"op": "piecewise_diff_class", "a": a, "p": p, "q": [q0, q1, q2],
                 "p_a": p_a, "q_a": q_a, "dp_a": dp_a, "dq_a": q1 + 2 * q2 * a,
                 "cls": target, "deriv": deriv}
        return [check], _diff_answer(check)
    raise RuntimeError(f"72.18: no valid {target} draw in {_MAX_DRAWS_72_18} tries")


@renders("piecewise_diff_class", goal="∃f′(a)?")
def _render_piecewise_diff_class(c: dict) -> tuple[str, ...]:
    a = Fraction(int(c["a"]))
    p = [Fraction(int(v)) for v in c["p"]]
    q = [Fraction(int(v)) for v in c["q"]]
    lines: list[str] = []
    p_line, p_a = _poly_value_lines(p, a, "p")
    q_line, q_a = _poly_value_lines(q, a, "q")
    lines += [*p_line, *q_line, "fact: ∃f′(a)⇒lim_(x→a)f=f(a)"]
    if p_a != q_a:
        lines.append(f"gate: lim_(x→a⁻)f={num(p_a)}≠{num(q_a)}=f(a) ⇒ ∄f′(a)")
        return tuple(lines)
    lines.append(f"gate: lim_(x→a⁻)f={num(p_a)}=f(a)")
    dp, dq = _derivative(p), _derivative(q)
    lines.append(f"rw: p′(x)={_poly_txt(dp)}, q′(x)={_poly_txt(dq)}")
    dp_line, dp_a = _poly_value_lines(dp, a, "p′")
    dq_line, dq_a = _poly_value_lines(dq, a, "q′")
    lines += [*dp_line, *dq_line]
    if dp_a != dq_a:
        lines.append(f"gate: f′₋(a)={num(dp_a)}≠{num(dq_a)}=f′₊(a) ⇒ ∄f′(a)")
    else:
        lines.append(f"gate: f′₋(a)=f′₊(a) ⇒ f′(a)={num(dp_a)}")
    return tuple(lines)


@sibling("72.18", "72.8", "VERD", build=_build_72_18,
         inputs={"piecewise_diff_class": ("a", "p", "q")})
def _ask_72_18(checks: Sequence[dict], old: Optional[str]) -> Ask:
    c = find_check(checks, "piecewise_diff_class")
    p_txt = _poly_txt([Fraction(int(v)) for v in c["p"]])
    q_txt = _poly_txt([Fraction(int(v)) for v in c["q"]])
    a = grp(int(c["a"]))
    question = (
        f"f=p on x<a and f=q on x≥a, with p(x)={p_txt}, q(x)={q_txt}, a={a}. Decide whether f "
        f"is differentiable at a: compare p(a) with q(a), then p′(a) with q′(a). Answer "
        f"discontinuous, continuous_not_differentiable, or differentiable with f′(a)."
    )
    return Ask(question=question, given=f"p(x)={p_txt}, q(x)={q_txt}, a={a}", goal="∃f′(a)?",
               answer=_diff_answer(c))


# ---------------------------------------------------------------------------
# 72.13 beside 72.3: inf/sup attainment asked. lo_closed/hi_closed are
# genuine inputs (independent coin flips in the builder) disclosed as the
# interval's own bracket notation; attained is their exact echo. The bracket
# glyph is not a "word" (D-16 keys on letters), so this is a plain VERD.
# ---------------------------------------------------------------------------


@sibling(
    "72.13", "72.3", "VERD",
    inputs={"sup_inf_attain": ("lo_num", "lo_den", "hi_num", "hi_den", "lo_closed", "hi_closed")},
)
def _ask_72_13(checks: Sequence[dict], old: Optional[str]) -> Ask:
    c = find_check(checks, "sup_inf_attain")
    lo, hi = Fraction(c["lo_num"], c["lo_den"]), Fraction(c["hi_num"], c["hi_den"])
    lo_b, hi_b = ("[" if c["lo_closed"] else "("), ("]" if c["hi_closed"] else ")")
    interval = f"{lo_b}{lo},{hi}{hi_b}"
    question = (
        f"S={interval}. Decide whether inf S is attained and whether sup S is attained. "
        f"Answer inf_att=true/false and sup_att=true/false."
    )
    given = _m(f"S={interval}")
    answer = f"inf_att={str(c['lo_closed']).lower()}{LABEL_SEP}sup_att={str(c['hi_closed']).lower()}"
    return Ask(question=question, given=given, goal="inf S∈S? ∧ sup S∈S?", answer=answer)


# ---------------------------------------------------------------------------
# 72.14 beside 72.4: compactness asked, same bracket-is-not-a-word reasoning
# as 72.13. The optional pole is a genuine input the renderer sometimes adds
# lines about (independent of compact/not_compact); it is disclosed the same
# symbolic way on every draw where it is present, dropped where it is not.
# ---------------------------------------------------------------------------


@sibling(
    "72.14", "72.4", "VERD",
    inputs={"interval_compact_gate": ("lo", "hi", "lo_closed", "hi_closed", "pole")},
)
def _ask_72_14(checks: Sequence[dict], old: Optional[str]) -> Ask:
    c = find_check(checks, "interval_compact_gate")
    lo, hi = Fraction(*c["lo"]), Fraction(*c["hi"])
    lo_b, hi_b = ("[" if c["lo_closed"] else "("), ("]" if c["hi_closed"] else ")")
    interval = f"{lo_b}{lo},{hi}{hi_b}"
    pole = c.get("pole")
    if isinstance(pole, dict):
        p = Fraction(*pole["p"])
        question = f"I={interval}, with a candidate point p={p}. Decide whether I is compact."
        given = _m(f"I={interval}, p={p}")
    else:
        question = f"I={interval}. Decide whether I is compact."
        given = _m(f"I={interval}")
    question += " Answer compact or not_compact."
    return Ask(question=question, given=given, goal="I compact?", answer=old)


# ---------------------------------------------------------------------------
# 72.15 beside 72.5: IVT asked, f rendered via _poly_txt so the question and
# the `rw:` restatement cannot drift (D-11). No notation-determines-verdict
# risk here: the degree distribution is drawn before, and independently of,
# the IVT_ok/IVT_na branch.
# ---------------------------------------------------------------------------


@sibling("72.15", "72.5", "VERD", inputs={"ivt_bracket": ("f_poly", "lo", "hi", "target")})
def _ask_72_15(checks: Sequence[dict], old: Optional[str]) -> Ask:
    c = find_check(checks, "ivt_bracket")
    coeffs = _coefs(c["f_poly"])
    lo, hi, target = Fraction(*c["lo"]), Fraction(*c["hi"]), Fraction(*c["target"])
    poly = _poly_txt(coeffs)
    question = (
        f"Let f(x)={poly}. On [{lo},{hi}], decide whether the Intermediate Value Theorem "
        f"guarantees a solution of f(x)={target}. Answer IVT_ok or IVT_na."
    )
    given = f"f(x)={poly}, " + _m(f"[{lo},{hi}], t={target}")
    return Ask(question=question, given=given, goal="x: f(x)=t", answer=old)


# ---------------------------------------------------------------------------
# 72.16 beside 72.6, 72.20 beside 72.10: min/max asked, f via _poly_txt.
# 72.10 (Assembly) also certifies compactness and an IVT root, both left as
# disclosed-elsewhere distractors since the parent's own answer is min/max
# only; both are deterministic functions of f_poly/lo/hi already stated.
# ---------------------------------------------------------------------------


def _accept_minmax(checks: Sequence[dict]) -> bool:
    """Redraw an instance whose min or max equals an interval endpoint the
    question prints (f(lo)=lo, say): a coincidence that lets the answer be
    copied from the question (D-15; the test gate found it on 72.16). A value
    equal to a coefficient is not redrawn: f(0) is the constant term whenever
    the extremum sits at x=0, which the model must still derive, and redrawing
    it would remove every x=0 extremum from the stage."""
    c = find_check(checks, "evt_gate")
    ends = {Fraction(*c["lo"]), Fraction(*c["hi"])}
    return Fraction(*c["min"]) not in ends and Fraction(*c["max"]) not in ends


@sibling("72.20", "72.10", "VAL", accept=_accept_minmax, inputs={"evt_gate": ("f_poly", "lo", "hi")})
@sibling("72.16", "72.6", "VAL", accept=_accept_minmax, inputs={"evt_gate": ("f_poly", "lo", "hi")})
def _ask_minmax(checks: Sequence[dict], old: Optional[str]) -> Ask:
    c = find_check(checks, "evt_gate")
    coeffs = _coefs(c["f_poly"])
    lo, hi = Fraction(*c["lo"]), Fraction(*c["hi"])
    minimum, maximum = Fraction(*c["min"]), Fraction(*c["max"])
    poly = _poly_txt(coeffs)
    question = f"Let f(x)={poly} on [{lo},{hi}]. Find min f and max f."
    given = f"f(x)={poly}, " + _m(f"[{lo},{hi}]")
    answer = f"min={rat(minimum)}{LABEL_SEP}max={rat(maximum)}"
    return Ask(question=question, given=given, goal="min f, max f", answer=answer)


# ---------------------------------------------------------------------------
# 72.17 beside 72.7: uniform-continuity delta (base-point-free) asked.
# ---------------------------------------------------------------------------


@sibling("72.17", "72.7", "VAL", inputs={"eps_delta_linear": ("slope", "eps")})
def _ask_72_17(checks: Sequence[dict], old: Optional[str]) -> Ask:
    c = find_check(checks, "eps_delta_linear")
    slope, eps = Fraction(*c["slope"]), Fraction(*c["eps"])
    question = (
        f"A function satisfies |f(x)-f(y)|=|m||x-y| for every x,y, with slope m={slope}. "
        f"For eps={eps}, find the largest delta>0, usable at every point, such that "
        f"|x-y|<delta guarantees |f(x)-f(y)|<eps."
    )
    given = _m(f"uniform slope={slope}, eps={eps}")
    return Ask(
        question=question, given=given, goal="δ(ε)",
        answer=f"delta={rat(Fraction(_after('delta', old)))}",
    )


# ---------------------------------------------------------------------------
# 72.19 beside 72.9: Riemann sum S asked, f via _poly_txt.
# ---------------------------------------------------------------------------


@sibling("72.19", "72.9", "VAL", inputs={"riemann_sum": ("partition", "rule", "f_poly")})
def _ask_72_19(checks: Sequence[dict], old: Optional[str]) -> Ask:
    c = find_check(checks, "riemann_sum")
    partition = [Fraction(*p) for p in c["partition"]]
    coeffs = _coefs(c["f_poly"])
    rule = c["rule"]
    cells = len(partition) - 1
    a, b = partition[0], partition[-1]
    poly = _poly_txt(coeffs)
    question = f"Using the {rule} rule with {cells} cells on [{a},{b}], compute the Riemann sum S for f(x)={poly}."
    given = f"{rule} sum, {cells} cells on " + _m(f"[{a},{b}]") + f", f(x)={poly}"
    value = Fraction(*c["value"])
    return Ask(question=question, given=given, goal="Σ f(x_i)Δx", answer=f"S={rat(value)}")


# ---------------------------------------------------------------------------
# 73.9 beside 73.1: w asked from a closed Gaussian expression (TERM, label
# w=). cmod2 is a disclosed-elsewhere distractor (|w|^2, never asked).
# ---------------------------------------------------------------------------


@sibling("73.9", "73.1", "VAL", inputs={"gaussian_rat_arith": ("expr",)})
def _ask_73_9(checks: Sequence[dict], old: Optional[str]) -> Ask:
    c = find_check(checks, "gaussian_rat_arith")
    expr_txt = _render_expr_73_1(c["expr"])
    result = _frac4(c["result"])
    question = f"Let w={expr_txt}. Find w."
    given = _m(f"w={expr_txt}")
    return Ask(question=question, given=given, goal="w", answer=f"w={cx(*result)}")


# ---------------------------------------------------------------------------
# 73.10 beside 73.2: z^n asked.
# ---------------------------------------------------------------------------


@sibling("73.10", "73.2", "VAL", inputs={"demoivre_pow": ("z", "n")})
def _ask_73_10(checks: Sequence[dict], old: Optional[str]) -> Ask:
    c = find_check(checks, "demoivre_pow")
    z, n = _cx_ascii(c["z"]), c["n"]
    result = _frac4(c["result"])
    question = f"Let z={z}. Find z^{n}."
    given = _m(f"z={z}, n={n}")
    return Ask(question=question, given=given, goal="zⁿ", answer=f"z^{n}={cx(*result)}")


# ---------------------------------------------------------------------------
# 73.11 beside 73.3: |z_i-z_j|^2 asked; n, the pair and d (the sqrt radicand
# used in the answer) are disclosed.
# ---------------------------------------------------------------------------


@sibling("73.11", "73.3", "VAL", inputs={"roots_of_unity": ("n", "d", "side_pair")})
def _ask_73_11(checks: Sequence[dict], old: Optional[str]) -> Ask:
    c = find_check(checks, "roots_of_unity")
    n, d = c["n"], c["d"]
    i, j = c["side_pair"]
    question = (
        f"The {n}-th roots of unity are z_k=cos(2πk/{n})+i sin(2πk/{n}) for k=0,...,{n - 1}. "
        f"Using √{d} for any irrational part, find |z_{i}-z_{j}|^2."
    )
    given = f"z_k=cos(2πk/{n})+i sin(2πk/{n}), k=0,...,{n - 1}; i={i}, j={j}"
    return Ask(
        question=question, given=given, goal="|z_i−z_j|²",
        answer=f"side2={_surd_val(c['side2'], d)}",
    )


# ---------------------------------------------------------------------------
# 73.12 beside 73.4: w asked from the az+b transform (TERM, label w=).
# ---------------------------------------------------------------------------


@sibling("73.12", "73.4", "VAL", inputs={"gaussian_rat_arith": ("expr",)})
def _ask_73_12(checks: Sequence[dict], old: Optional[str]) -> Ask:
    c = find_check(checks, "gaussian_rat_arith")
    expr_txt = _render_expr_73_4(c["expr"])
    result = _frac4(c["result"])
    question = f"{expr_txt}. Find w."
    given = _m(expr_txt)
    return Ask(question=question, given=given, goal="w", answer=f"w={cx(*result)}")


# ---------------------------------------------------------------------------
# 73.13 beside 73.5: on_circle and on_line both asked. mode is forced to
# "both" (accept) so on_circle is always the first answer field under a
# single sentence shape, instead of splitting into 3 sentence shapes keyed
# by which predicate(s) the parent happened to draw.
# ---------------------------------------------------------------------------


def _accept_73_13(checks: Sequence[dict]) -> bool:
    c = find_check(checks, "complex_circle_line")
    return "on_circle" in c and "on_line" in c


@sibling(
    "73.13", "73.5", "VERD", accept=_accept_73_13,
    inputs={"complex_circle_line": ("z", "center", "r2", "alpha", "k")},
)
def _ask_73_13(checks: Sequence[dict], old: Optional[str]) -> Ask:
    c = find_check(checks, "complex_circle_line")
    z, center = _cx_ascii(c["z"]), _cx_ascii(c["center"])
    r2 = Fraction(*c["r2"])
    alpha, k = _cx_ascii(c["alpha"]), Fraction(*c["k"])
    question = (
        f"Let z={z}. Decide whether |z-({center})|^2={r2}, and whether Re(({alpha})z)={k}. "
        f"Answer on_circle=true/false and on_line=true/false."
    )
    given = _m(f"z={z}, |z-({center})|^2={r2}, Re(({alpha})z)={k}")
    answer = f"on_circle={str(c['on_circle']).lower()}{LABEL_SEP}on_line={str(c['on_line']).lower()}"
    return Ask(question=question, given=given, goal="|z−c|²=r²? ∧ Re(αz)=k?", answer=answer)


# ---------------------------------------------------------------------------
# 73.14 beside 73.6: conj_forced asked. NEW instance (build=): the parent's
# own two branches sit at different degrees (quadratic real-coefficient vs.
# linear non-real), which would make the printed term count a free shortcut
# to the verdict. Here every draw is the quadratic p(x)=(x-root)(x-s):
# s=conj(root) gives real coefficients (conj_forced), any other s does not
# (checked below, not merely assumed), so both verdicts occur at the same
# degree. conj_forced is read back from the check, which the existing
# conj_pair_gate op re-derives from coeffs and refutes on a mismatch, so a
# construction bug here fails certification instead of teaching a lie.
# ---------------------------------------------------------------------------


def _g4_of(z) -> list[int]:
    return [z[0].numerator, z[0].denominator, z[1].numerator, z[1].denominator]


def _build_73_14(rng: random.Random) -> tuple[list[dict], str]:
    a = Fraction(rng.randint(-6, 6))
    b = Fraction(rng.choice([-6, -5, -4, -3, -2, -1, 1, 2, 3, 4, 5, 6]))  # nonzero: a genuine complex root
    root = (a, b)
    if rng.random() < 0.5:
        s = (a, -b)  # conj(root): the quadratic collapses to real coefficients
    else:
        s = (a + Fraction(rng.randint(-4, 4)), b + Fraction(rng.choice([-3, -2, -1, 1, 2, 3])))
        if s == (a, -b):  # the offset coincidentally landed on conj(root); nudge off it
            s = (s[0] + 1, s[1])
    c1 = (-(root[0] + s[0]), -(root[1] + s[1]))  # -(root+s), the x^1 coefficient
    c0 = (root[0] * s[0] - root[1] * s[1], root[0] * s[1] + root[1] * s[0])  # root*s, the x^0 coefficient
    conj_forced = c1[1] == 0 and c0[1] == 0
    coeffs = [_g4_of(c0), _g4_of(c1), [1, 1, 0, 1]]
    check = {"op": "conj_pair_gate", "coeffs": coeffs, "root": _g4_of(root), "conj_forced": conj_forced}
    return [check], ("conj_forced" if conj_forced else "conj_not_forced")


@sibling("73.14", "73.6", "VERD", build=_build_73_14, inputs={"conj_pair_gate": ("coeffs", "root")})
def _ask_73_14(checks: Sequence[dict], old: Optional[str]) -> Ask:
    c = find_check(checks, "conj_pair_gate")
    poly = _gpoly_txt(c["coeffs"])
    root = _cx_ascii(c["root"])
    question = (
        f"Let p(x)={poly}, with root r={root}. Determine whether p's coefficients are all "
        f"real, and state whether the conjugate of r is forced to also be a root. "
        f"Answer conj_forced or conj_not_forced."
    )
    given = _m(f"p(x)={poly}, root={root}")
    return Ask(question=question, given=given, goal="z̄ root?", answer="conj_forced" if c["conj_forced"] else "conj_not_forced")


# ---------------------------------------------------------------------------
# 73.15 beside 73.7: Mobius value or pole asked (VV). The pole/non-pole split
# is a genuine computation (cz+d=0?), not visible in the map's text, so no
# accept filter is needed: both outcomes occur under the one sentence shape.
# ---------------------------------------------------------------------------


@sibling("73.15", "73.7", "VV", inputs={"mobius_eval": ("a", "b", "c", "d", "z")})
def _ask_73_15(checks: Sequence[dict], old: Optional[str]) -> Ask:
    c = find_check(checks, "mobius_eval")
    a, b = _cx_ascii(c["a"]), _cx_ascii(c["b"])
    cc, d, z = _cx_ascii(c["c"]), _cx_ascii(c["d"]), _cx_ascii(c["z"])
    map_str = f"(({a})z+({b}))/(({cc})z+({d}))"
    question = (
        f"Let w={map_str}, evaluated at z={z}. Decide whether the denominator ({cc})z+({d}) "
        f"is zero at this z. If it is not zero, answer defined, w=<value>; if it is zero, answer pole."
    )
    given = _m(f"w={map_str}, z={z}")
    # The branch follows the certified result's presence (a pole draw carries
    # no ``result``), so the answer never trusts a flag the question could echo.
    if c.get("result") is None:
        answer = "pole"
    else:
        result = _frac4(c["result"])
        answer = f"defined{LABEL_SEP}w={cx(*result)}"
    return Ask(question=question, given=given, goal="(az+b)/(cz+d)", answer=answer)


# ---------------------------------------------------------------------------
# 73.16 beside 73.8: w asked from the assembly transform (TERM, label w=).
# roots_of_unity's side_pair is disclosed even though unused for w: it is
# drawn independently of the affine map (a separate rng draw inside the
# parent's own builder), so without disclosure two draws could share this
# exact question while differing in the (otherwise unmentioned) roots-of-
# unity trace segment. d never appears in the render at 4th roots (every 4th
# root of unity is rational), so only the pair needs stating.
# ---------------------------------------------------------------------------


@sibling(
    "73.16", "73.8", "VAL",
    inputs={"gaussian_rat_arith": ("expr",), "roots_of_unity": ("side_pair",)},
)
def _ask_73_16(checks: Sequence[dict], old: Optional[str]) -> Ask:
    arith = find_check(checks, "gaussian_rat_arith")
    roots = find_check(checks, "roots_of_unity")
    expr_txt = _render_expr_73_8(arith["expr"])
    i, j = roots["side_pair"]
    result = _frac4(arith["result"])
    question = (
        f"{expr_txt}. Find w. (Separately, roots z_{i} and z_{j} of unity are compared "
        f"elsewhere; not needed for w.)"
    )
    given = _m(f"{expr_txt}; roots z_{i}, z_{j} compared elsewhere")
    return Ask(question=question, given=given, goal="w", answer=f"w={cx(*result)}")
