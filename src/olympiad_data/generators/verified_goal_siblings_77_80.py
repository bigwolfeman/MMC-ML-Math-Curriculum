"""Sibling stages for bands 77-80 (Numerical / Information-Learning / Modeling /
Measure-Probability), per M71 ``QUESTIONS-71-84.md`` Section 6 and the SIB-71-W77
worker brief.

Pattern: see ``verified_goal_siblings_71`` (the reference module) and
``verified_goal_siblings_base`` for what a spec supplies. Every ``ask`` here
reads its values directly from the checks' own certified fields (never from
``old``) so the answer is a pure function of ``checks`` -- the same fields the
oracle in ``_ops_dynamics.py`` / ``_ops_information.py`` already verifies, and
the same fields the cluster's own binders in ``_answer_bind_c77_80.py`` read.
This makes the sibling's answer trivially equal to
``spec.ask(checks, parent_binder(checks)).answer`` for any ``old`` value,
because ``old`` is never consulted.

TERM-rule accounting (worker brief): of this cluster's 7 TERM stages, only
77.1 (``round_half_up`` -> a bare value, no label) needs no sibling. 77.5,
77.6, 77.7, 78.1's H/H(p,q) sub-lanes and 79.4, 79.5 all carry a label
(``I=``, ``D=``, ``kappa=``, ``H=``, ``net=``, ``x=``) and get one. 79.7
(ASKS) also carries a label (``I=``) and gets a sibling that keeps its
already-grounded question and strips the label.

Three NEW-instance stages (no corrected question of the old instance exists):

* 78.2 (78.12): the old ``dyadic_part`` is a partial sum over whichever
  cells of a mixed joint table happen to have a power-of-two likelihood
  ratio -- not a quantity anyone would ask for, and the goal line already
  says ``I(X;Y)`` while the answer gives only part of it. A brute-force
  search up to denominator 128 found NO 2x2 table with all four cell
  ratios dyadic except the independent (MI=0) ones -- constructing a
  *fully* dyadic 2x2 table forces triviality. The fix instead builds a
  joint table from a dyadic marginal distribution and a bijection
  (``Y=sigma(X)``): every nonzero cell then has ratio ``1/p_i``, dyadic by
  construction, so ``dyadic_part`` equals the FULL ``I(X;Y)=H(X)`` and the
  goal line is finally true of the answer.
* 80.6 (80.14): the old surface prints the image verbatim
  (``image [-2,0]``), a 400/400 leak the string-matching detector missed
  because the notation differs (``image=-2..0``). Rather than ask for the
  image (a two-step endpoint substitution that does not exercise the
  stage's actual content, the Jacobian density transform), the new
  instance asks for the transformed density ``f_Y`` at a disclosed point,
  which needs the Jacobian and is not printed anywhere in the question.
* 80.5 (80.13): the old check keeps the query window only in the density
  lane, so any question over it either hides the window (the trace still
  integrates over it) or marks the lane (COV-C: window≠support meant
  ``density`` 115/115). The new instance keeps the window in every lane and
  computes the lane from g (``poly_density_window``).
"""
from __future__ import annotations

import itertools
import random
import re
from fractions import Fraction
from typing import Optional, Sequence

from olympiad_data.certification.oracles._ops_util import as_int
from olympiad_data.generators.trace_notation import MINUS, num, paren_divisor
from olympiad_data.generators.verified_goal_breadth_c3 import (
    _dyadic_dist,
    _dyadic_log2,
    _poly_integrate,
    _quadratic_nonneg_on,
    _surface_poly,
)
from olympiad_data.generators.verified_goal_siblings_base import (
    LABEL_SEP, Ask, find_check, grp, rat as srat, sibling,
)
from olympiad_data.generators.verified_goal_steps import renders
from olympiad_data.generators.verified_goal_steps_c3 import (
    _poly_density_normalize as _shared_density_lines,
)

__all__ = ["OPS"]


def _safe_idx(i, n: int) -> int:
    """Clamp a possibly-poisoned index field (D-15 test) to a valid range.

    Only the ANSWER reads this field (never the question), so a poisoned
    value must not crash -- it is fine for the answer to come out wrong
    under poisoning, since the test only re-checks ``.question``.
    """
    return i if isinstance(i, int) and not isinstance(i, bool) and 0 <= i < n else 0


def _fr(pair) -> Fraction:
    return Fraction(pair[0], pair[1])


def _frx(value) -> Fraction:
    """A field that may come from ``_emit_poly`` (bare int OR ``[n, d]``)."""
    if isinstance(value, int) and not isinstance(value, bool):
        return Fraction(value)
    return Fraction(value[0], value[1])


def _m(text: str) -> str:
    """Every ASCII minus in a given/question literal becomes U+2212."""
    return text.replace("-", MINUS)


def _pair(value) -> list[int]:
    frac = Fraction(value)
    return [frac.numerator, frac.denominator]


# ---------------------------------------------------------------------------
# Leak-free rejection sampling (D-15's leak test, mirrored locally: the real
# checker lives in scripts/audit_sibling_gates.py, a scripts-path import that
# does not belong in shipped generator code). A stage whose answer can
# coincidentally equal one of its OWN disclosed numbers (e.g. net=r_in when
# c*S happens to be 0) redraws rather than ships a lucky-seed leak.
# ---------------------------------------------------------------------------

_NUM_RE = re.compile(r"^[-−]?\d[\d,]*(?:/\d[\d,]*)?$")


def _answer_fields(answer: str) -> list[str]:
    body = answer.strip()
    if (body.startswith("(") and body.endswith(")")) or (body.startswith("[") and body.endswith("]")):
        body = body[1:-1]
    out = []
    for field in re.split(r",\s+|;\s*", body):
        value = field.rsplit("=", 1)[-1].strip()
        value = value.replace("−", "-")
        if _NUM_RE.match(value):
            out.append(value)
    return out


def _in_question(value: str, question: str) -> bool:
    q = question.replace("−", "-")
    plain = value.replace(",", "")
    for v in {value, plain}:
        if re.search(r"(?<![\d/.])" + re.escape(v) + r"(?![\d/.])", q):
            return True
    return False


def _no_leak(question: str, answer: str) -> bool:
    return not any(len(f.replace("-", "")) >= 2 and _in_question(f, question)
                   for f in _answer_fields(answer))


def _leak_guard(ask_name: str, extra=None):
    """``accept`` factory: redraw unless ``ask_name``'s question/answer is leak-free.

    ``ask_name`` is looked up in this module's globals at CALL time (the
    ``ask`` function it names is defined right after the ``@sibling(...)``
    decorator that needs this factory, so it does not exist yet at decoration
    time). ``extra``, if given, is another ``accept``-shaped predicate ANDed
    in first (branch-selection filters compose with the leak guard).
    """

    def _guard(checks):
        if extra is not None and not extra(checks):
            return False
        ask_fn = globals()[ask_name]
        ask = ask_fn(checks, None)
        return _no_leak(ask.question, ask.answer)

    return _guard


_SUBSCRIPT_ZERO_THREE = "₀₁₂₃"


def _labeled_coeffs(coeffs: Sequence[Fraction], length: int = 4) -> str:
    """A polynomial's coefficients as ``c0=.., c1=.., ...``, zero-padded to a
    FIXED length. Bare ``_surface_poly`` text varies in structure (a term
    disappears when its coefficient is 0, and a coefficient of +-1 omits its
    digit), which fragments the D-16 masked-template key on STRUCTURE, not
    just numbers -- this format keeps the same shape at every degree, so
    masking collapses every draw of a stage to one template.
    """
    padded = list(coeffs) + [Fraction(0)] * (length - len(coeffs))
    return ", ".join(f"c{_SUBSCRIPT_ZERO_THREE[i]}={srat(c)}" for i, c in enumerate(padded))


def _labeled_dim(vec) -> str:
    """A 4-vector (M,L,T,Θ) as ``M=.., L=.., T=.., Θ=..``.

    A bare ``(v0,v1,v2,v3)`` tuple's D-16 masked shape depends on WHICH
    entries are negative (the masking regex's greedy digit-comma run breaks
    at an embedded minus sign, so ``(0,3,-1,0)`` masks to two tokens and
    ``(0,0,0,0)`` masks to one) -- this format keeps one token per component
    regardless of sign.
    """
    labels = ("M", "L", "T", "Θ")
    return ", ".join(f"{lab}={grp(v)}" for lab, v in zip(labels, vec))


# ===========================================================================
# Band 77 -- Numerical Methods / Approximation
# ===========================================================================

# 77.1 (round_half_up): no sibling. Answer is the bare rounded value ("17",
# "7.15", "30.826") with no label or extra field -- exactly the TERM rule's
# no-sibling case.


# ---------------------------------------------------------------------------
# 77.9 beside 77.2: relative error defined? -> rho, else rel_undefined
# ---------------------------------------------------------------------------


@sibling("77.9", "77.2", "VV", accept=_leak_guard("_ask_77_9"),
         inputs={"error_propagation_first_order": ("deriv_at_x", "dx_bound", "f_at_x")})
def _ask_77_9(checks, old) -> Ask:
    c = find_check(checks, "error_propagation_first_order")
    deriv = _fr(c["deriv_at_x"])
    dx = _fr(c["dx_bound"])
    fx = _fr(c["f_at_x"])
    defined = fx != 0
    answer = (f"defined{LABEL_SEP}rho={srat(abs(deriv) * dx / abs(fx))}" if defined
              else "rel_undefined")
    return Ask(
        question=(f"Let f satisfy f'(x)={srat(deriv)} "
                  f"and |Δx|≤{srat(dx)} near x, with |Δy|≤|f'(x)|·|Δx| by the first-order "
                  f"bound. Given f(x)={srat(fx)}, decide whether the relative error "
                  f"ρ=|Δy|/|f(x)| is defined. If defined, give ρ; if not, give rel_undefined."),
        given=_m(f"f′(x)={srat(deriv)}, |Δx|≤{srat(dx)}, f(x)={srat(fx)}"),
        goal="|Δy|/|f(x)| defined? ∧ ρ",
        answer=answer,
    )


# ---------------------------------------------------------------------------
# 77.10 beside 77.3: bisection -- bracketed or no_sign_change
# ---------------------------------------------------------------------------


@sibling("77.10", "77.3", "VV",
         inputs={"bisection_bracket": ("poly", "lo", "hi", "brackets")})
def _ask_77_10(checks, old) -> Ask:
    c = find_check(checks, "bisection_bracket")
    coeff0 = as_int(c["poly"][0], "poly[0]")
    radicand = -coeff0
    if "brackets" in c:
        chain = c["brackets"]
        lo0, hi0 = _fr(chain[0][0]), _fr(chain[0][1])
        halvings = len(chain) - 1
        a, b = _fr(chain[-1][0]), _fr(chain[-1][1])
        answer = f"sign_change{LABEL_SEP}bracket=({srat(a)}, {srat(b)})"
    else:
        lo0, hi0 = _fr(c["lo"]), _fr(c["hi"])
        halvings = 0
        answer = "no_sign_change"
    return Ask(
        question=(f"Let f(x)=x²−{grp(radicand)} on [{srat(lo0)},{srat(hi0)}]. Attempt "
                  f"{halvings} halvings of the bisection method. Decide whether the starting "
                  f"bracket has a sign change. If it does, give the resulting bracket "
                  f"(a, b); if not, give no_sign_change."),
        given=_m(f"f=x^2-{radicand} on [{srat(lo0)},{srat(hi0)}], {halvings} halvings"),
        goal="sign change? ∧ [a_k,b_k]",
        answer=answer,
    )


# ---------------------------------------------------------------------------
# 77.11 beside 77.4: Newton step -- zero_derivative or x1
# ---------------------------------------------------------------------------


@sibling("77.11", "77.4", "VV",
         inputs={"newton_root_step": ("poly", "x0_num", "x0_den")})
def _ask_77_11(checks, old) -> Ask:
    c = find_check(checks, "newton_root_step")
    coeff0 = as_int(c["poly"][0], "poly[0]")
    radicand = -coeff0
    x0 = Fraction(c["x0_num"], c["x0_den"])
    if "x1_num" in c:
        x1 = Fraction(c["x1_num"], c["x1_den"])
        answer = f"regular{LABEL_SEP}x1={srat(x1)}"
    else:
        answer = "zero_derivative"
    return Ask(
        question=(f"Let f(x)=x²−{grp(radicand)}, x₀={srat(x0)}. Decide whether f′(x₀)=0. "
                  f"If so, give zero_derivative; if not, give the one Newton step x₁."),
        given=_m(f"f=x^2-{radicand}, x0={srat(x0)}"),
        goal="f′(x₀) zero? ∧ x₁",
        answer=answer,
    )


# ---------------------------------------------------------------------------
# 77.12 beside 77.5: trapezoid/midpoint quadrature value
# ---------------------------------------------------------------------------


@sibling("77.12", "77.5", "VAL",
         inputs={"quadrature_trap_mid": ("poly", "lo", "hi", "n", "rule")})
def _ask_77_12(checks, old) -> Ask:
    c = find_check(checks, "quadrature_trap_mid")
    coeffs = [_frx(p) for p in c["poly"]]
    lo, hi = _fr(c["lo"]), _fr(c["hi"])
    n, rule = c["n"], c["rule"]
    value = _fr(c["value"])
    return Ask(
        question=(f"Let f(x)={_surface_poly(coeffs)} on [{srat(lo)},{srat(hi)}]. Use the "
                  f"{rule} rule with n={n} subintervals to find ∫f dx."),
        given=_m(f"{rule} n={n} for f(x)={_surface_poly(coeffs)} on [{srat(lo)},{srat(hi)}]"),
        goal="∫f dx",
        answer=srat(value),
    )


# ---------------------------------------------------------------------------
# 77.13 beside 77.6: finite difference -- undefined or D
# ---------------------------------------------------------------------------


@sibling("77.13", "77.6", "VV",
         inputs={"finite_difference": ("poly", "x", "h", "rule")})
def _ask_77_13(checks, old) -> Ask:
    c = find_check(checks, "finite_difference")
    coeffs = [_frx(p) for p in c["poly"]]
    x = _fr(c["x"])
    h = _fr(c["h"])
    coeff_txt = _labeled_coeffs(coeffs)
    question = (f"Let f have coefficients (ascending degree) {coeff_txt}, x={srat(x)}, "
                f"h={srat(h)}. Decide whether the difference quotient Δf/h is defined. If "
                f"not, give undefined; if so, give D.")
    if "value" in c:
        rule = c["rule"]
        value = _fr(c["value"])
        answer = f"defined{LABEL_SEP}D={srat(value)}"
        given = _m(f"{rule} quotient for f(x)={_surface_poly(coeffs)} at x={srat(x)}, h={srat(h)}")
    else:
        answer = "undefined"
        given = _m(f"quotient for f(x)={_surface_poly(coeffs)} at x={srat(x)}, h={srat(h)}")
    return Ask(
        question=question,
        given=given,
        goal="Δf/h defined? ∧ D",
        answer=answer,
    )


# ---------------------------------------------------------------------------
# 77.14 beside 77.7: condition number -- undefined or kappa
# ---------------------------------------------------------------------------


@sibling("77.14", "77.7", "VV",
         inputs={"condition_number_rel": ("poly", "x")})
def _ask_77_14(checks, old) -> Ask:
    c = find_check(checks, "condition_number_rel")
    coeffs = [_frx(p) for p in c["poly"]]
    x = _fr(c["x"])
    if "kappa" in c:
        kappa = _fr(c["kappa"])
        answer = f"defined{LABEL_SEP}kappa={srat(kappa)}"
    else:
        answer = "undefined"
    coeff_txt = _labeled_coeffs(coeffs)
    return Ask(
        question=(f"Let f have coefficients (ascending degree) {coeff_txt}, x={srat(x)}. "
                  f"Decide whether the condition number κ=|x·f′(x)/f(x)| is defined. If "
                  f"not, give undefined; if so, give κ."),
        given=_m(f"f(x)={_surface_poly(coeffs)} at x={srat(x)}"),
        goal="κ defined? ∧ κ",
        answer=answer,
    )


# ---------------------------------------------------------------------------
# 77.15 beside 77.8: approximation assembly -- final Newton estimate x1
# ---------------------------------------------------------------------------


@sibling("77.15", "77.8", "VAL", inputs={
    "bisection_bracket": ("poly", "brackets"),
    "newton_root_step": ("x0_num", "x0_den"),
    "abs_diff_lt": ("tol",),
})
def _ask_77_15(checks, old) -> Ask:
    bis = find_check(checks, "bisection_bracket")
    newton = find_check(checks, "newton_root_step")
    tol_c = find_check(checks, "abs_diff_lt")
    radicand = -as_int(bis["poly"][0], "poly[0]")
    lo0, hi0 = _fr(bis["brackets"][0][0]), _fr(bis["brackets"][0][1])
    x0 = Fraction(newton["x0_num"], newton["x0_den"])
    x1 = Fraction(newton["x1_num"], newton["x1_den"])
    tol = _fr(tol_c["tol"])
    return Ask(
        question=(f"Approximate sqrt({grp(radicand)}) starting from the bracket "
                  f"[{srat(lo0)},{srat(hi0)}]. Take 1 bisection halving, then 1 Newton step "
                  f"from x₀={srat(x0)}, and check the result against tolerance "
                  f"tol={srat(tol)}. Find the Newton estimate x₁."),
        given=_m(f"sqrt({radicand}) from [{srat(lo0)},{srat(hi0)}], 1 halving, "
                 f"Newton x0={srat(x0)}, tol {srat(tol)}"),
        goal="x₁",
        answer=srat(x1),
    )


# ===========================================================================
# Band 78 -- Information Theory and Statistical Learning Lite
# ===========================================================================


# ---------------------------------------------------------------------------
# 78.10 beside 78.1 (entropy / cross-entropy sub-lanes): H(p) or H(p,q)
# ---------------------------------------------------------------------------


def _accept_entropy_or_cross(checks: Sequence[dict]) -> bool:
    op = checks[0].get("op")
    return op in ("entropy_dyadic", "cross_entropy_dyadic")


@sibling("78.10", "78.1", "VAL", accept=_accept_entropy_or_cross,
         inputs={"entropy_dyadic": ("probs",), "cross_entropy_dyadic": ("p", "q")})
def _ask_78_10(checks, old) -> Ask:
    c = checks[0]
    if c["op"] == "entropy_dyadic":
        probs = [_fr(p) for p in c["probs"]]
        h = sum((-p * _dyadic_log2(p) for p in probs if p != 0), Fraction(0))
        p_txt = "(" + ",".join(srat(p) for p in probs) + ")"
        return Ask(
            question=(f"Let p={p_txt} be a probability distribution over dyadic "
                      f"probabilities. Find its entropy H(p)=Σp_i·(−log₂p_i)."),
            given=f"p={p_txt}",
            goal="H(p)",
            answer=srat(h),
        )
    p = [_fr(x) for x in c["p"]]
    q = [_fr(x) for x in c["q"]]
    h_pq = sum((-pi * _dyadic_log2(qi) for pi, qi in zip(p, q)), Fraction(0))
    p_txt = "(" + ",".join(srat(x) for x in p) + ")"
    q_txt = "(" + ",".join(srat(x) for x in q) + ")"
    return Ask(
        question=(f"Let p={p_txt} and q={q_txt} be probability distributions, q dyadic. "
                  f"Find the cross-entropy H(p,q)=Σp_i·(−log₂q_i)."),
        given=f"p={p_txt}, q={q_txt}",
        goal="H(p,q)",
        answer=srat(h_pq),
    )


# ---------------------------------------------------------------------------
# 78.11 beside 78.1 (KL sub-lane): finite or infinite
# ---------------------------------------------------------------------------


def _accept_kl(checks: Sequence[dict]) -> bool:
    return checks[0].get("op") == "kl_support_gate"


@sibling("78.11", "78.1", "VERD", accept=_accept_kl,
         inputs={"kl_support_gate": ("p", "q")})
def _ask_78_11(checks, old) -> Ask:
    c = find_check(checks, "kl_support_gate")
    p = [_fr(x) for x in c["p"]]
    q = [_fr(x) for x in c["q"]]
    finite = all(qi != 0 for pi, qi in zip(p, q) if pi != 0)
    p_txt = "(" + ",".join(srat(x) for x in p) + ")"
    q_txt = "(" + ",".join(srat(x) for x in q) + ")"
    p_lab = ", ".join(f"p{_SUBSCRIPT_ZERO_THREE[i] if i < 4 else i}={srat(x)}" for i, x in enumerate(p))
    q_lab = ", ".join(f"q{_SUBSCRIPT_ZERO_THREE[i] if i < 4 else i}={srat(x)}" for i, x in enumerate(q))
    return Ask(
        question=(f"Let p have {p_lab} and q have {q_lab} (probability distributions). "
                  f"Decide whether the KL divergence D(p‖q)=Σp_i·log₂(p_i/q_i) is finite. "
                  f"Answer finite or infinite."),
        given=f"p={p_txt}, q={q_txt}",
        goal="D(p‖q)<∞?",
        answer="finite" if finite else "infinite",
    )


# ---------------------------------------------------------------------------
# 78.12 beside 78.2 (NEW): mutual information of a dyadic bijective table
# ---------------------------------------------------------------------------


def _build_78_12(rng: random.Random) -> tuple[list[dict], str]:
    # max_len=3, not 5: the shared mi_table_dyadic renderer lists every ZERO
    # cell of the n^2 table on one line (n^2-n of them; n=5 -> 20 zero cells),
    # so n=5 measured 896 tokens and n=4 (16 cells) still measured 730 against
    # the 512 ceiling, even after the question switched to sparse (i,j,p)
    # triples. n<=3 (<=9 cells) keeps 2 of the 7 pool entries -- the answer
    # I(X;Y)=H(X) depends only on the base distribution's values, not the
    # bijection's permutation, so distinct_a is 2 at any n; this is the same
    # token-budget cap the parent's own 78.9 comment documents (there, capping
    # max_len for an identical reason).
    probs = _dyadic_dist(rng, max_len=3)
    n = len(probs)
    perm = list(range(n))
    rng.shuffle(perm)
    joint = [[Fraction(0) for _ in range(n)] for _ in range(n)]
    for i in range(n):
        joint[i][perm[i]] = probs[i]
    row_marg = [sum(row) for row in joint]
    col_marg = [sum(joint[i][j] for i in range(n)) for j in range(n)]
    dyadic_part = Fraction(0)
    zero_cells: list[list[int]] = []
    for i in range(n):
        for j in range(n):
            if joint[i][j] == 0:
                zero_cells.append([i, j])
            else:
                ratio = joint[i][j] / (row_marg[i] * col_marg[j])
                dyadic_part += joint[i][j] * _dyadic_log2(ratio)
    check = {
        "op": "mi_table_dyadic",
        "joint": [[_pair(cell) for cell in row] for row in joint],
        "row_marg": [_pair(m) for m in row_marg],
        "col_marg": [_pair(m) for m in col_marg],
        "dyadic_part": _pair(dyadic_part),
        "symbolic_terms": [],
        "omitted_cells": zero_cells,
    }
    return [check], f"I={num(dyadic_part)}"


@sibling("78.12", "78.2", "VAL", build=_build_78_12,
         inputs={"mi_table_dyadic": ("joint",)})
def _ask_78_12(checks, old) -> Ask:
    c = find_check(checks, "mi_table_dyadic")
    joint = [[_fr(cell) for cell in row] for row in c["joint"]]
    n = len(joint)
    # Every row has exactly one nonzero cell (a bijection Y=sigma(X)): the
    # dense n^2 table is almost all zeros and was the token blow-up (5x5 =
    # 25 printed cells for a 5-point instance, 896 tokens measured). The
    # sparse (row, col, value) triples say exactly the same thing -- every
    # other cell is zero because Y is a bijection of X -- in n triples.
    entries = []
    for i, row in enumerate(joint):
        for j, value in enumerate(row):
            if value != 0:
                entries.append((i, j, value))
                break
    table = ",".join(f"({i},{j},{srat(value)})" for i, j, value in entries)
    row_marg = [sum(row) for row in joint]
    col_marg = [sum(joint[i][j] for i in range(n)) for j in range(n)]
    dyadic_part = Fraction(0)
    for i, j, value in entries:
        ratio = value / (row_marg[i] * col_marg[j])
        dyadic_part += value * _dyadic_log2(ratio)
    return Ask(
        question=(f"Let X,Y over {{0..{n-1}}} be a bijection (Y=σ(X)) with "
                  f"P(X=i,Y=j)=p at each (i,j,p)=[{table}] and 0 elsewhere. "
                  f"Find the mutual information I(X;Y)."),
        given=f"P (i,j,p)=[{table}], 0 elsewhere",
        goal="I(X;Y)",
        answer=srat(dyadic_part),
    )


# ---------------------------------------------------------------------------
# 78.13 beside 78.3: MLE argmax theta
# ---------------------------------------------------------------------------


@sibling("78.13", "78.3", "VAL",
         inputs={"likelihood_compare": ("k", "n", "candidates")})
def _ask_78_13(checks, old) -> Ask:
    c = find_check(checks, "likelihood_compare")
    k, n = c["k"], c["n"]
    candidates = [_fr(t) for t in c["candidates"]]
    argmax = _safe_idx(c["argmax"], len(candidates))
    cand_txt = "[" + ",".join(srat(t) for t in candidates) + "]"
    return Ask(
        question=(f"A coin shows k={k} heads in n={n} tosses. Candidates 0..{len(candidates)-1} "
                  f"are θ∈{cand_txt} in order. Find the index of the θ that maximises the "
                  f"likelihood L(θ)=θ^k(1−θ)^(n−k)."),
        given=f"k={k}, n={n}, theta={cand_txt}",
        goal="argmax_i L(θ_i)",
        answer=grp(argmax),
    )


# ---------------------------------------------------------------------------
# 78.14 beside 78.4: bias-variance MSE
# ---------------------------------------------------------------------------


@sibling("78.14", "78.4", "VAL", accept=_leak_guard("_ask_78_14"),
         inputs={"bias_variance_mse": ("theta_num", "theta_den", "support", "probs")})
def _ask_78_14(checks, old) -> Ask:
    c = find_check(checks, "bias_variance_mse")
    theta = Fraction(c["theta_num"], c["theta_den"])
    support = [_fr(x) for x in c["support"]]
    probs = [_fr(x) for x in c["probs"]]
    mse = _fr(c["mse"])
    pairs = ", ".join(f"({srat(x)},{srat(p)})" for x, p in zip(support, probs))
    return Ask(
        question=(f"An estimator T targets θ={srat(theta)} and takes value x with "
                  f"probability P(x) over the pairs (x,P): {pairs}. Find its mean squared "
                  f"error MSE=E[(T−θ)²]."),
        given=f"theta={srat(theta)}, T with (x,P): {pairs}",
        goal="MSE",
        answer=srat(mse),
    )


# ---------------------------------------------------------------------------
# 78.15 beside 78.5: regularized risk argmin model index
# ---------------------------------------------------------------------------


@sibling("78.15", "78.5", "VAL",
         inputs={"regularized_risk_argmin": ("lam", "models")})
def _ask_78_15(checks, old) -> Ask:
    c = find_check(checks, "regularized_risk_argmin")
    lam = _fr(c["lam"])
    models = c["models"]
    argmin = _safe_idx(c["argmin"], len(models))
    models_txt = ", ".join(f"({srat(_fr(m['loss']))},{srat(_fr(m['norm2']))})" for m in models)
    return Ask(
        question=(f"Models 0..{len(models)-1} have (loss,‖w‖²)=[{models_txt}]. With "
                  f"λ={srat(lam)}, find the index of the model minimising J=loss+λ·‖w‖²."),
        given=f"lam={srat(lam)}, models (loss,|w|^2)=[{models_txt}]",
        goal="argmin_i J_i",
        answer=grp(argmin),
    )


# ---------------------------------------------------------------------------
# 78.16 beside 78.6: logistic pre-activation z
# ---------------------------------------------------------------------------


@sibling("78.16", "78.6", "VAL",
         inputs={"sensitivity_percent": ("exponents", "deltas_pct")})
def _ask_78_16(checks, old) -> Ask:
    c = find_check(checks, "sensitivity_percent")
    weights = c["exponents"][:-1]
    features = [_fr(d) for d in c["deltas_pct"][:-1]]
    bias_val = _fr(c["deltas_pct"][-1])
    z = _fr(c["result_pct"])
    w_txt = "[" + ",".join(grp(w) for w in weights) + "]"
    x_txt = "[" + ",".join(srat(x) for x in features) + "]"
    return Ask(
        question=(f"Let w={w_txt}, x={x_txt}, b={srat(bias_val)}. Find the pre-activation "
                  f"z=w·x+b."),
        given=f"w={w_txt}, x={x_txt}, b={srat(bias_val)}",
        goal="z=w·x+b",
        answer=srat(z),
    )


# ---------------------------------------------------------------------------
# 78.17 beside 78.7: Brier score
# ---------------------------------------------------------------------------


@sibling("78.17", "78.7", "VAL", accept=_leak_guard("_ask_78_17"),
         inputs={"brier_calibration": ("forecasts",)})
def _ask_78_17(checks, old) -> Ask:
    c = find_check(checks, "brier_calibration")
    forecasts = [(_fr(p), y) for p, y in c["forecasts"]]
    brier = _fr(c["sample_brier"])
    txt = ";".join(f"({srat(p)},{y})" for p, y in forecasts)
    return Ask(
        question=(f"A forecaster gives probability p and observes outcome y∈{{0,1}} on "
                  f"(p,y)=[{txt}]. Find the Brier score B=Σ(p_j−y_j)²/N."),
        given=f"forecasts (p,y)=[{txt}]",
        goal="B",
        answer=srat(brier),
    )


# ---------------------------------------------------------------------------
# 78.18 beside 78.8: VC dimension
# ---------------------------------------------------------------------------


def _labelings_txt(labelings) -> str:
    """The witness the renderer's shatter proof actually uses per labeling.

    ``shatter_points``/``upper_points`` name only the SAMPLE, not the
    threshold/interval-endpoint/halfplane witness each labeling was proved
    with (a list of rational scalars either way: one test point for
    threshold, two endpoints for interval, the (u,v,w) coefficients for
    halfplane) -- the renderer's derivation lines read the witness, drawn
    independently of the sample, so two draws that share the same sample can
    render two different (but both valid) proofs. Disclosing the witness
    fixes the trace to one shape per question.
    """
    parts = []
    for lab in labelings:
        witness_txt = ",".join(srat(_fr(item)) for item in lab["witness"])
        labels_txt = ",".join(str(v) for v in lab["labels"])
        parts.append(f"[{witness_txt}]→[{labels_txt}]")
    return "; ".join(parts)


def _accept_not_halfplane(checks: Sequence[dict]) -> bool:
    """Drop the halfplane branch: it draws 8 labelings (2^3), each needing its
    own disclosed (u,v,w) witness once the trace-shape fix above is applied,
    and measured 662 tokens against the 512 ceiling (threshold/interval need
    only 2 and 4). The parent's OWN comment at 78.9 documents the same kind of
    token-budget cap (there, max_len); this is that cap applied here, not a
    silent trade -- the answer space still spans VC=1 and VC=2 (threshold,
    interval), only VC=3 (halfplane) is excluded.
    """
    return find_check(checks, "vc_class_shatter")["class"] != "halfplane"


@sibling("78.18", "78.8", "VAL", accept=_accept_not_halfplane,
         inputs={"vc_class_shatter": ("class", "shatter_points", "upper_points", "labelings")})
def _ask_78_18(checks, old) -> Ask:
    c = find_check(checks, "vc_class_shatter")
    cls = c["class"]
    dimension = len(c["shatter_points"])
    w_txt = _labelings_txt(c["labelings"])
    if cls == "threshold":
        pts = ",".join(srat(_fr(p)) for p in c["upper_points"])
        clause = "the threshold class H={x: x≥t}"
    elif cls == "interval":
        pts = ",".join(srat(_fr(p)) for p in c["upper_points"])
        clause = "the interval class H={x: a≤x≤b}"
    else:
        pts = ";".join(f"({srat(_fr(x))},{srat(_fr(y))})" for x, y in c["upper_points"])
        clause = "the halfplane class H={(x,y): ux+vy≥w}"
    return Ask(
        question=(f"For {clause}, sample points {pts}, with the labelings witnessed by "
                  f"{w_txt}. Find the VC dimension VC(H)."),
        given=f"H={cls}; S={pts}; witness {w_txt}",
        goal="VC(H)",
        answer=grp(dimension),
    )


# ---------------------------------------------------------------------------
# 78.19 beside 78.9: info/learning assembly -- H(p) and argmax theta
# ---------------------------------------------------------------------------


@sibling("78.19", "78.9", "VAL", inputs={
    "entropy_dyadic": ("probs",),
    "likelihood_compare": ("k", "n", "candidates"),
})
def _ask_78_19(checks, old) -> Ask:
    ent = find_check(checks, "entropy_dyadic")
    mle = find_check(checks, "likelihood_compare")
    probs = [_fr(p) for p in ent["probs"]]
    h = sum((-p * _dyadic_log2(p) for p in probs if p != 0), Fraction(0))
    k, n = mle["k"], mle["n"]
    candidates = [_fr(t) for t in mle["candidates"]]
    argmax = _safe_idx(mle["argmax"], len(candidates))
    p_txt = "(" + ",".join(srat(p) for p in probs) + ")"
    cand_txt = "[" + ",".join(srat(t) for t in candidates) + "]"
    return Ask(
        question=(f"Let p={p_txt} (dyadic). Find H(p). Also θ∈{cand_txt} (index "
                  f"0..{len(candidates)-1}), k={k} heads in n={n} tosses. Find the index "
                  f"maximising L(θ)=θ^k(1−θ)^(n−k)."),
        given=f"p={p_txt}, k={k}, n={n}, theta={cand_txt}",
        goal="H(p) ∧ argmax_i L(θ_i)",
        answer=f"H={srat(h)}{LABEL_SEP}i={grp(argmax)}",
    )


# ===========================================================================
# Band 79 -- Mathematical Modeling and Dimensional Reasoning
# ===========================================================================


def _dim_txt(vec) -> str:
    return "(" + ",".join(grp(v) for v in vec) + ")"


_SUBSCRIPT_DIGITS = "₀₁₂₃₄₅₆₇₈₉"


def _sub(i: int) -> str:
    return "".join(_SUBSCRIPT_DIGITS[int(ch)] for ch in str(i))


# ---------------------------------------------------------------------------
# 79.9 beside 79.1: dimensional consistency verdict
# ---------------------------------------------------------------------------


def _accept_two_terms(checks: Sequence[dict]) -> bool:
    """Pin the addend count to 2 (the builder draws 2 or 3 for the
    'consistent' branch): a variable term count fragments the D-16 masked
    question template (one more ``dᵢ: ...`` group per extra term), and the
    3-term draws are a strict subset of the same math (repeat the same
    dimension vector once more), so nothing is lost by always asking about 2.
    """
    return len(find_check(checks, "dim_vector_check")["terms"]) == 2


@sibling("79.9", "79.1", "VERD", accept=_accept_two_terms, inputs={
    "dim_vector_check": ("mode", "terms"),
    "unit_product": ("factors",),
})
def _ask_79_9(checks, old) -> Ask:
    add_c = find_check(checks, "dim_vector_check")
    mul_c = find_check(checks, "unit_product")
    terms = add_c["terms"]
    f1, f2 = mul_c["factors"]
    valid = add_c["valid"]
    d_txt = "; ".join(f"d{_sub(i + 1)}: {_labeled_dim(t)}" for i, t in enumerate(terms))
    sum_expr = "+".join(f"d{_sub(i + 1)}" for i in range(len(terms)))
    u_txt = f"u₁: {_labeled_dim(f1)}; u₂: {_labeled_dim(f2)}"
    return Ask(
        question=(f"Quantities have dimension vectors {d_txt}. Separately, factors have "
                  f"dimension vectors {u_txt} (their product's own dimension vector is not "
                  f"asked here). They are added as {sum_expr}. Decide whether the sum is "
                  f"dimensionally consistent. Answer consistent or inconsistent."),
        given=_m(f"{'; '.join(f'd{i+1}={_dim_txt(t)}' for i, t in enumerate(terms))}; "
                 f"u1={_dim_txt(f1)}, u2={_dim_txt(f2)}"),
        goal="Σdᵢ consistent?",
        answer="consistent" if valid else "inconsistent",
    )


# ---------------------------------------------------------------------------
# 79.10 beside 79.2: scale power law
# ---------------------------------------------------------------------------


@sibling("79.10", "79.2", "VAL",
         inputs={"scale_power_law": ("exponent", "factor")})
def _ask_79_10(checks, old) -> Ask:
    c = find_check(checks, "scale_power_law")
    exponent = c["exponent"]
    factor = _fr(c["factor"])
    result = _fr(c["result"])
    return Ask(
        question=(f"Q scales as Q∝x^{grp(exponent)}. Under x→{srat(factor)}·x, find the "
                  f"ratio Q(kx)/Q(x)."),
        given=_m(f"x->{srat(factor)}x, Q~x^{exponent}"),
        goal="Q(kx)/Q(x)",
        answer=srat(result),
    )


# ---------------------------------------------------------------------------
# 79.11 beside 79.3: dimensionless verdict
# ---------------------------------------------------------------------------


@sibling("79.11", "79.3", "VERD",
         inputs={"dim_vector_check": ("mode", "terms")})
def _ask_79_11(checks, old) -> Ask:
    c = find_check(checks, "dim_vector_check")
    mode = c["mode"]
    a, b = c["terms"]
    if mode == "mul":
        result = c["result"]
        dimensionless = all(v == 0 for v in result)
        clause = "the product Q=q₁·q₂"
    else:
        dimensionless = c["valid"]
        clause = "the sum Q=q₁+q₂"
    return Ask(
        question=(f"q₁ has {_labeled_dim(a)}; q₂ has {_labeled_dim(b)}. Decide whether "
                  f"{clause} is dimensionless. Answer dimensionless or not_dimensionless."),
        given=_m(f"[q1]={_dim_txt(a)}, [q2]={_dim_txt(b)}, op={'*' if mode == 'mul' else '+'}"),
        goal="[Q] dimensionless?",
        answer="dimensionless" if dimensionless else "not_dimensionless",
    )


# ---------------------------------------------------------------------------
# 79.12 beside 79.4: tank balance net rate
# ---------------------------------------------------------------------------


@sibling("79.12", "79.4", "VAL", accept=_leak_guard("_ask_79_12"),
         inputs={"balance_eval": ("in_rate", "out_coef", "state")})
def _ask_79_12(checks, old) -> Ask:
    c = find_check(checks, "balance_eval")
    in_rate = _fr(c["in_rate"])
    out_coef = _fr(c["out_coef"])
    state = _fr(c["state"])
    net = _fr(c["net"])
    return Ask(
        question=(f"A tank obeys dS/dt=r_in−c·S with r_in={srat(in_rate)}, c={srat(out_coef)}, "
                  f"S={srat(state)}. Find dS/dt."),
        given=_m(f"dS/dt = {srat(in_rate)} - {srat(out_coef)}*{srat(state)}"),
        goal="dS/dt",
        answer=srat(net),
    )


# ---------------------------------------------------------------------------
# 79.13 beside 79.5: equilibrium x
# ---------------------------------------------------------------------------


@sibling("79.13", "79.5", "VAL",
         inputs={"balance_eval": ("in_rate", "out_coef")})
def _ask_79_13(checks, old) -> Ask:
    c = find_check(checks, "balance_eval")
    in_rate = _fr(c["in_rate"])
    out_coef = _fr(c["out_coef"])
    x_eq = _fr(c["state"])
    return Ask(
        question=(f"At equilibrium, k·x=mg with k={srat(out_coef)} and mg={srat(in_rate)}. "
                  f"Find x."),
        given=_m(f"kx=mg: {srat(out_coef)}*x = {srat(in_rate)}"),
        goal="x",
        answer=srat(x_eq),
    )


# ---------------------------------------------------------------------------
# 79.14 beside 79.6: parameter sensitivity sum
# ---------------------------------------------------------------------------


@sibling("79.14", "79.6", "VAL", accept=_leak_guard("_ask_79_14"),
         inputs={"sensitivity_percent": ("exponents", "deltas_pct")})
def _ask_79_14(checks, old) -> Ask:
    c = find_check(checks, "sensitivity_percent")
    exponents = c["exponents"]
    deltas = [_fr(d) for d in c["deltas_pct"]]
    result = _fr(c["result_pct"])
    e_txt = "[" + ",".join(grp(e) for e in exponents) + "]"
    d_txt = "[" + ",".join(srat(d) for d in deltas) + "]"
    return Ask(
        question=(f"Q depends on parameters with exponents e={e_txt}. Under fractional "
                  f"shifts d={d_txt}, find the first-order relative change "
                  f"σ=Σe_i·d_i."),
        given=_m(f"exponents {e_txt}, shifts {d_txt}"),
        goal="σ=Σe_i·d_i",
        answer=srat(result),
    )


# ---------------------------------------------------------------------------
# 79.15 beside 79.7: model prediction (ASKS, strip the I= label)
# ---------------------------------------------------------------------------


@sibling("79.15", "79.7", "VAL", accept=_leak_guard("_ask_79_15"),
         inputs={"model_fit_inverse_square": ("data", "predict_r")})
def _ask_79_15(checks, old) -> Ask:
    c = find_check(checks, "model_fit_inverse_square")
    predict_r = c["predict_r"]
    predict = Fraction(c["predict_num"], c["predict_den"])
    rows = []
    for r, value in c["data"]:
        v = Fraction(value) if isinstance(value, int) else _fr(value)
        rows.append(f"({r},{srat(v)})")
    data_txt = "[" + ",".join(rows) + "]"
    return Ask(
        question=(f"A model has I·r²=C for data (r,I)={data_txt}. Predict I at r={predict_r}."),
        given=_m(f"(r,I)={data_txt}; predict r={predict_r}"),
        goal="C, I(r*)",
        answer=srat(predict),
    )


# ---------------------------------------------------------------------------
# 79.16 beside 79.8: modeling assembly -- net and scale
# ---------------------------------------------------------------------------


@sibling("79.16", "79.8", "VAL", accept=_leak_guard("_ask_79_16"), inputs={
    "balance_eval": ("in_rate", "out_coef", "state"),
    "dim_vector_check": ("terms",),
    "sensitivity_percent": ("exponents", "deltas_pct"),
    "scale_power_law": ("exponent", "factor"),
})
def _ask_79_16(checks, old) -> Ask:
    bal = find_check(checks, "balance_eval")
    dim = find_check(checks, "dim_vector_check")
    sens = find_check(checks, "sensitivity_percent")
    scale_c = find_check(checks, "scale_power_law")
    in_rate, out_coef, state = _fr(bal["in_rate"]), _fr(bal["out_coef"]), _fr(bal["state"])
    net = _fr(bal["net"])
    vec_a = dim["terms"][0]
    exponents = sens["exponents"]
    deltas = [_fr(d) for d in sens["deltas_pct"]]
    sens_result = _fr(sens["result_pct"])
    exponent = scale_c["exponent"]
    factor = _fr(scale_c["factor"])
    scale_result = _fr(scale_c["result"])
    e_txt = "[" + ",".join(grp(e) for e in exponents) + "]"
    d_txt = "[" + ",".join(srat(d) for d in deltas) + "]"
    return Ask(
        question=(f"dS/dt={srat(in_rate)}-{srat(out_coef)}*{srat(state)}; [q]={_dim_txt(vec_a)}*[q]^-1; "
                  f"e={e_txt}, d={d_txt}; Q~x^{grp(exponent)}, x→{srat(factor)}·x. "
                  f"Find net=dS/dt and scale=Q(kx)/Q(x)."),
        # No given echo: with it the DSL record reached 529 tokens (seeds 1-400).
        given=None,
        goal="dS/dt ∧ [Q] ∧ σ ∧ Q(kx)/Q(x)",
        answer=f"net={srat(net)}{LABEL_SEP}scale={srat(scale_result)}",
    )


# ===========================================================================
# Band 80 -- Measure/Integration and Probability Bridge Lite
# ===========================================================================


def _mu_txt(atoms) -> str:
    return "mu: " + ", ".join(f"{a}={srat(_fr(m))}" for a, m in atoms)


def _f_txt(f_table) -> str:
    return "f: " + ", ".join(f"{a}={srat(_fr(v))}" for a, v in f_table)


def _set_txt(ids) -> str:
    return "{" + ",".join(ids) + "}"


# ---------------------------------------------------------------------------
# 80.9 beside 80.1: measure of a union
# ---------------------------------------------------------------------------


@sibling("80.9", "80.1", "VAL",
         inputs={"finite_additivity": ("atoms", "A", "B")})
def _ask_80_9(checks, old) -> Ask:
    c = find_check(checks, "finite_additivity")
    atoms = c["atoms"]
    a_ids, b_ids = c["A"], c["B"]
    mu_union = _fr(c["mu_union"])
    return Ask(
        question=(f"{_mu_txt(atoms)}. Let A={_set_txt(a_ids)}, B={_set_txt(b_ids)}. Find "
                  f"μ(A∪B)."),
        given=f"{_mu_txt(atoms)}; A={_set_txt(a_ids)}, B={_set_txt(b_ids)}",
        goal="μ(A∪B)",
        answer=srat(mu_union),
    )


# ---------------------------------------------------------------------------
# 80.10 beside 80.2: simple integral value
# ---------------------------------------------------------------------------


@sibling("80.10", "80.2", "VAL",
         inputs={"simple_integral": ("atoms_mu", "f_table")})
def _ask_80_10(checks, old) -> Ask:
    c = find_check(checks, "simple_integral")
    atoms = c["atoms_mu"]
    f_table = c["f_table"]
    integral = _fr(c["integral"])
    return Ask(
        question=f"{_mu_txt(atoms)}. {_f_txt(f_table)}. Find ∫f dμ=Σf(a)·μ(a).",
        given=f"{_mu_txt(atoms)}; {_f_txt(f_table)}",
        goal="∫f dμ",
        answer=srat(integral),
    )


# ---------------------------------------------------------------------------
# 80.11 beside 80.3: expectation via mu/mu(Omega)
# ---------------------------------------------------------------------------


@sibling("80.11", "80.3", "VAL", accept=_leak_guard("_ask_80_11"),
         inputs={"simple_integral": ("atoms_mu", "f_table")})
def _ask_80_11(checks, old) -> Ask:
    c = find_check(checks, "simple_integral")
    atoms = c["atoms_mu"]
    f_table = c["f_table"]
    expectation = _fr(c["P_norm"])
    return Ask(
        question=(f"{_mu_txt(atoms)}. {_f_txt(f_table)}. Treating μ/μ(Ω) as a probability, "
                  f"find E[X]=∫X dμ/μ(Ω)."),
        given=f"{_mu_txt(atoms)}; {_f_txt(f_table)}",
        goal="E[X]",
        answer=srat(expectation),
    )


# ---------------------------------------------------------------------------
# 80.12 beside 80.4: CDF value F(t)
# ---------------------------------------------------------------------------


@sibling("80.12", "80.4", "VAL", accept=_leak_guard("_ask_80_12"),
         inputs={"cdf_survival": ("support_probs", "t")})
def _ask_80_12(checks, old) -> Ask:
    c = find_check(checks, "cdf_survival")
    entries = [(_fr(x), _fr(p)) for x, p in c["support_probs"]]
    t = _fr(c["t"])
    f_t = _fr(c["F_t"])
    pairs = ", ".join(f"({srat(x)},{srat(p)})" for x, p in entries)
    return Ask(
        question=f"X has support (x,P): {pairs}. Find the CDF value F(t)=P(X≤t) at t={srat(t)}.",
        given=f"support (x,P): {pairs}; t={srat(t)}",
        goal="F(t)",
        answer=srat(f_t),
    )


# ---------------------------------------------------------------------------
# 80.13 beside 80.5 (NEW instance): density normalization -- no_c / no_density /
# density with c and P(W)
#
# The first version reused 80.5's instance. 80.5 draws a query window W in every
# lane but keeps it in the check only in the density lane, so the sibling printed
# the support as the "window" in the two rejection lanes: window≠support meant
# `density` in 115/115 draws and never otherwise (COV-C). The parent check cannot
# carry the window, so this stage draws its own instance and keeps W in every lane
# (op `poly_density_window`, oracle in `_ops_siblings.py`).
#
# The lane is computed from g, never drawn as a label: h (2 or 3) is drawn first, then a
# lane (1/3 each), then g uniformly among the integer quadratics (coefficients in
# [-3,3]) whose computed lane on [0,h] is that one. So h, the coefficient ranges
# and the window distribution are the same in every lane, and only the integral
# and the sign scan tell them apart.
# ---------------------------------------------------------------------------


def _density_lane(coeffs: tuple[int, int, int], h: int) -> str:
    mass = _poly_integrate([Fraction(v) for v in coeffs], Fraction(0), Fraction(h))
    if mass == 0:
        return "no_c"
    scaled = [Fraction(v) / mass for v in coeffs]
    return "density" if _quadratic_nonneg_on(scaled, Fraction(0), Fraction(h)) else "no_density"


_DENSITY_POOL_80_13: dict[tuple[int, str], list[tuple[int, int, int]]] = {}
for _h in range(2, 4):
    for _coeffs in itertools.product(range(-3, 4), repeat=3):
        if any(_coeffs):
            _DENSITY_POOL_80_13.setdefault((_h, _density_lane(_coeffs, _h)), []).append(_coeffs)
_DENSITY_LANES_80_13 = ("no_c", "no_density", "density")


def _build_80_13(rng: random.Random) -> tuple[list[dict], str]:
    h = rng.randint(2, 3)
    lane = rng.choice(_DENSITY_LANES_80_13)
    coeffs = rng.choice(_DENSITY_POOL_80_13[(h, lane)])
    # The window is [0,v], v in 1..h-1: a proper sub-window of the support, drawn
    # the same way in every lane. 80.5's quarter-aligned windows (3/4, 9/4) put
    # 64ths into a second antiderivative evaluation; measured over the WHOLE
    # instance space (every h, g and window, 3 spins each), windows [u,v] with
    # u>0 reach 517 StarCoder2 tokens and h=4 more, while [0,v] with h<=3 peaks at
    # 481. h>=2 so a proper integer sub-window exists.
    w_lo, w_hi = 0, rng.randint(1, h - 1)
    w_lo, w_hi = Fraction(w_lo), Fraction(w_hi)
    g = [Fraction(v) for v in coeffs]
    mass = _poly_integrate(g, Fraction(0), Fraction(h))
    check = {"op": "poly_density_window", "coeffs": list(coeffs), "lo": [0, 1], "hi": [h, 1],
             "w_lo": _pair(w_lo), "w_hi": _pair(w_hi), "mass": _pair(mass), "verdict": lane,
             "c": None if mass == 0 else _pair(1 / mass), "prob": None}
    if lane == "density":
        check["prob"] = _pair(_poly_integrate(g, w_lo, w_hi) / mass)
    return [check], lane


@renders("poly_density_window", goal="∃c: c·g density?∧P(W)")
def _render_poly_density_window(c: dict) -> tuple[str, ...]:
    """The shared 80.5 renderer (``poly_density_normalize``) drawn over this record:
    ∫g over the support, then c=1÷∫g, the sign scan of c·g, and ∫_W g with P=c·∫_W g
    in the density lane only (the rejection lanes stop at their gate)."""
    shared: dict = {"poly_c_coeffs": list(c["coeffs"]), "lo": c["lo"], "hi": c["hi"]}
    if c["verdict"] == "no_c":
        shared["c_exists"] = False
    else:
        shared["c_num"], shared["c_den"] = c["c"]
        if c["verdict"] == "density":
            shared.update({"prob_lo": c["w_lo"], "prob_hi": c["w_hi"],
                           "prob_num": c["prob"][0], "prob_den": c["prob"][1]})
    return tuple(_shared_density_lines(shared))


@sibling("80.13", "80.5", "VV", build=_build_80_13, accept=_leak_guard("_ask_80_13"),
         inputs={"poly_density_window": ("coeffs", "lo", "hi", "w_lo", "w_hi")})
def _ask_80_13(checks, old) -> Ask:
    c = find_check(checks, "poly_density_window")
    coeffs = [Fraction(v) for v in c["coeffs"]]
    lo, hi = _fr(c["lo"]), _fr(c["hi"])
    w_lo, w_hi = _fr(c["w_lo"]), _fr(c["w_hi"])
    verdict = c["verdict"]
    if verdict == "density":
        answer = f"density{LABEL_SEP}c={srat(_fr(c['c']))}{LABEL_SEP}P={srat(_fr(c['prob']))}"
    else:
        answer = verdict
    support = f"[{srat(lo)},{srat(hi)}]"
    window = f"[{srat(w_lo)},{srat(w_hi)}]"
    return Ask(
        question=(f"g has coefficients (ascending degree) {_labeled_coeffs(coeffs, length=3)} "
                  f"on {support}; query window {window}. Decide whether c·g is a probability "
                  f"density on {support} for some constant c (∫c·g=1, c·g≥0). Answer no_c if "
                  f"∫g=0, no_density if c·g<0 somewhere, else density, c and P=∫c·g over the window."),
        given=_m(f"g(x)={_surface_poly(coeffs)} on {support}, W={window}"),
        goal="∃c: c·g density?∧P(W)",
        answer=answer,
    )


# ---------------------------------------------------------------------------
# 80.14 beside 80.6 (NEW): affine-transformed density at a disclosed point
# ---------------------------------------------------------------------------


def _build_80_14(rng: random.Random) -> tuple[list[dict], str]:
    h = rng.randint(1, 4)
    a = Fraction(rng.choice([-3, -2, -1, 1, 2, 3]), rng.choice([1, 1, 2]))
    b = Fraction(rng.randint(-3, 3))
    u0 = Fraction(rng.randint(1, 4 * h - 1), 4)  # strictly inside (0, h)
    y0 = a * u0 + b
    fy0 = (2 * u0 / Fraction(h * h)) / abs(a)
    check = {
        "op": "affine_density_at_point",
        "h": h, "a": _pair(a), "b": _pair(b), "u0": _pair(u0), "y0": _pair(y0), "fy0": _pair(fy0),
    }
    return [check], f"fy={num(fy0)}"


@renders("affine_density_at_point", goal="f_Y(y₀)")
def _render_affine_density_at_point(c: dict) -> tuple[str, ...]:
    h = c["h"]
    a, b, u0, y0, fy0 = (_fr(c["a"]), _fr(c["b"]), _fr(c["u0"]), _fr(c["y0"]), _fr(c["fy0"]))
    fx_u0 = 2 * u0 / Fraction(h * h)
    b_sign = "+" if b >= 0 else ""
    inv_sign = MINUS if b >= 0 else "+"
    return (
        f"rw: f_X(x)=2x/h² on [0,h]",
        f"eval: y₀={num(a)}·{num(u0)}{b_sign}{num(b)}={num(y0)}",
        f"rw: u=(y−b)/a; f_Y(y)=f_X(u)/|a|",
        f"eval: u₀=({num(y0)}{inv_sign}{num(abs(b))})/{paren_divisor(a)}={num(u0)}",
        f"eval: f_X(u₀)=2·{num(u0)}/{num(h)}²={num(fx_u0)}",
        f"eval: f_Y(y₀)={num(fx_u0)}/{paren_divisor(abs(a))}={num(fy0)}",
    )


@sibling("80.14", "80.6", "VAL", build=_build_80_14, accept=_leak_guard("_ask_80_14"),
         inputs={"affine_density_at_point": ("h", "a", "b", "u0")})
def _ask_80_14(checks, old) -> Ask:
    c = find_check(checks, "affine_density_at_point")
    h = c["h"]
    a, b, u0 = _fr(c["a"]), _fr(c["b"]), _fr(c["u0"])
    fy0 = (2 * u0 / Fraction(h * h)) / abs(a)
    return Ask(
        question=(f"Let X have density f_X(x)=2x/h² on [0,h] with h={h}. Let Y=aX+b with "
                  f"a={srat(a)}, b={srat(b)}. Find f_Y(y) at y=a·{srat(u0)}+b."),
        given=_m(f"f_X(x)=2x/h^2 on [0,{h}], Y={srat(a)}X{'+' if b>=0 else ''}{srat(b)}, "
                 f"y0=a*{srat(u0)}+b"),
        goal="f_Y(y₀)",
        answer=srat(fy0),
    )


# The independent oracle op that certifies ``affine_density_at_point`` lives in
# ``certification/oracles/_ops_siblings.py`` (the one place ``verified_goal.py``
# loads NEW-instance sibling ops from); it is not re-declared here.


# ---------------------------------------------------------------------------
# 80.15 beside 80.7: total expectation
# ---------------------------------------------------------------------------


@sibling("80.15", "80.7", "VAL", accept=_leak_guard("_ask_80_15"),
         inputs={"total_expectation": ("parts",)})
def _ask_80_15(checks, old) -> Ask:
    c = find_check(checks, "total_expectation")
    parts = c["parts"]
    total = _fr(c["total"])
    txt = ", ".join(f"({srat(_fr(p['p']))},{srat(_fr(p['e']))})" for p in parts)
    return Ask(
        question=(f"A random variable X is split into parts with (P(B_i),E[X|B_i])="
                  f"[{txt}]. Find E[X]=Σp_i·e_i."),
        given=f"parts (P,E[X|B]): {txt}",
        goal="E[X]",
        answer=srat(total),
    )


# ---------------------------------------------------------------------------
# 80.16 beside 80.8: measure/probability assembly -- final E[X]
# ---------------------------------------------------------------------------


@sibling("80.16", "80.8", "VAL", inputs={
    "finite_additivity": ("atoms", "A", "B"),
    "simple_integral": ("f_table",),
})
def _ask_80_16(checks, old) -> Ask:
    add_c = find_check(checks, "finite_additivity")
    int_c = find_check(checks, "simple_integral")
    atoms = add_c["atoms"]
    a_ids, b_ids = add_c["A"], add_c["B"]
    f_table = int_c["f_table"]
    expectation = _fr(int_c["P_norm"])
    return Ask(
        question=(f"{_mu_txt(atoms)}. {_f_txt(f_table)}. Let A={_set_txt(a_ids)}, "
                  f"B={_set_txt(b_ids)} partition the atoms. Treating μ/μ(A∪B) as a "
                  f"probability, find E[X]."),
        given=(f"{_mu_txt(atoms)}; {_f_txt(f_table)}; A={_set_txt(a_ids)}, "
               f"B={_set_txt(b_ids)}, partition by atom"),
        goal="μ(A∪B) ∧ ∫f dμ ∧ E[X]",
        answer=srat(expectation),
    )
