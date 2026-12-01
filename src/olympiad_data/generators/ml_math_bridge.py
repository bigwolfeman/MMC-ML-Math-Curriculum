"""Stage 37 information-theory and ML-math bridge generators.

Rewritten under the 2026-07-19 teens-band trace grammar
(.agents/notes/archived/ai-notes/07-19-2026/Teens-Trace-Grammar/band_C/F37-ml-math-bridge.md):

- FLOATS DIE. The information lanes use EXACT dyadic/log₂ forms: softmax is
  normalization of integer weights (37.1), cross-entropy/entropy/KL use
  power-of-two probabilities so every log₂ is an integer (37.2/37.3/37.4). No
  12-sig-digit transcendental answers; every answer is derivable.
- The already-rational lanes (37.5–37.11) are sampled and show the
  mean-centering / normal-equation / handshake arithmetic.
- 37.12 is a GENUINE 2-leaf assembly (normalize sampled dyadic weights → p, then
  cross-entropy of the label under p), each leaf independently recomputed.
- Verifier data travels off-trace on ``Problem.cert_payload``.

Every trace carries a ``route:`` tactic atom; the question states all data.
"""

from __future__ import annotations

import base64
import json
import random
from collections.abc import Callable
from dataclasses import dataclass
from fractions import Fraction
from typing import Optional

from olympiad_data.generators.trace_ops_assembly import append_two_leaf as _two_leaf
from olympiad_data.core.types import Domain
from olympiad_data.generators.base import Problem, ProblemGenerator, ReasoningStep
from olympiad_data.generators.registry import GeneratorRegistry
from olympiad_data.generators.trace_dsl import Trace
from olympiad_data.generators.trace_notation import num as _num, paren as _paren, signed as _signed
from olympiad_data.utils import exact_linear as xl

__all__: list[str] = []

_CASE_TYPES = ("edge", "zero", "deterministic", "boundary", "wide")
_EDGE_WEIGHT = 0.15


def _payload(data: dict) -> str:
    raw = json.dumps(data, sort_keys=True, separators=(",", ":")).encode("utf-8")
    return "b64:" + base64.urlsafe_b64encode(raw).decode("ascii")


def _fr(x) -> str:
    """Display formatting: canonical U+2212 minus, for traces and answers.

    Traces used to mix glyphs -- `_fr` emitted ASCII '-' while `xl.lit_*`
    emitted U+2212, so stage 37.5 derived `Cov[0][1]=-16/3` and then answered
    `[[8/3,−16/3],...]`: the same value, two spellings, one line apart. The
    model had to learn a translation carrying no mathematical content, on the
    load-bearing path to the answer.
    """
    return _num(x)


def _pay(x) -> str:
    """Payload formatting: ASCII, for the JSON the oracle parses.

    Must NOT use the display minus -- the oracle reads these back through
    `Fraction(v)`/`int(v)`, and U+2212 is not accepted by either.
    """
    x = x if isinstance(x, Fraction) else Fraction(x)
    return str(x.numerator) if x.denominator == 1 else f"{x.numerator}/{x.denominator}"


def _tup(fracs) -> str:
    return "(" + ",".join(_fr(v) for v in fracs) + ")"


# --- shared line fragments -------------------------------------------------
# One definition each, used by every builder in this file. Written inline per
# builder they drifted immediately: `1·-2` (37.8), `+−1/16` (37.4) and
# `(-5+2+9+6)` (37.6) all shipped raw `str()` of negative ints into the trace,
# fusing signs with operators and mixing the minus glyph.

def _terms(values) -> str:
    """`a+b−c` — a sum with each sign attached to its own term."""
    return _num(values[0]) + "".join(_signed(v) for v in values[1:])


def _sq(value) -> str:
    """`5²` / `(−5)²` — parenthesised whenever `²` would bind too tightly.

    Without this, `131/9` squares to `131/9²`, which reads as 131/81.
    """
    rendered = _num(value)
    return f"{rendered}²" if rendered.isdigit() else f"({rendered})²"


def _products(pairs) -> str:
    """`a·b+c·(−d)` — a sum of products, negatives parenthesised.

    Folding a product's sign onto its leading operand (`4·(−4)` -> `−4·4`)
    keeps the value but shows the wrong operands.
    """
    return "+".join(f"{_paren(a)}·{_paren(b)}" for a, b in pairs)


def _dyadic(rng, size):
    """A complete dyadic distribution: fractions summing to 1, each 2^-k."""
    dist = [Fraction(1)]
    while len(dist) < size:
        i = rng.randrange(len(dist))
        h = dist[i] / 2
        dist[i] = h
        dist.insert(i + 1, h)
    return dist


def _exp2(p) -> int:
    """Exponent e for a dyadic prob p = 1/2^e (e = -log2 p)."""
    return p.denominator.bit_length() - 1


def _spin(q_core, surface, title, lane, rng):
    subject = title[:1].lower() + title[1:]
    variants = [
        f"{q_core} Data: {surface}.",
        f"{title}. {q_core} Given {surface}.",
        f"Compute this {subject}. Values: {surface}.",
        f"{q_core} Here {surface}.",
        f"Work the exact case. {q_core} Data: {surface}.",
        f"Task ({subject}): {q_core} Setup: {surface}.",
        f"{q_core} Use the stated data: {surface}.",
        f"Compute exactly. {q_core} Inputs: {surface}.",
    ]
    if lane == "edge":
        variants += [f"Edge case — {q_core} Check: {surface}.", f"Boundary {subject}: {q_core} Data: {surface}."]
    return rng.choice(variants)


# --------------------------------------------------------------------------
def _b_softmax(lane, rng):  # 37.1 exact normalization of integer weights
    n = rng.randint(2, 4)
    w = [rng.randint(1, 8) for _ in range(n)]
    s = sum(w)
    p = [Fraction(wi, s) for wi in w]
    surface = f"w={_tup(w)}"
    ans = _tup(p)
    data = {"family": "normalize_weights", "w": w}

    # `rw: p=(1/3,2/3)` showed only the reduced result, so both the division by
    # Sw and the gcd reduction happened off-trace. Showing the raw quotients
    # first makes each component one visible division of stated values.
    raw = "(" + ",".join(f"{wi}/{s}" for wi in w) + ")"
    reduced = _tup(p)

    def steps(qs):
        return (Trace(qs).given(surface).goal("p=w/Σw").route("normalize")
                .eval(f"Σw={'+'.join(str(x) for x in w)}={s}")
                .rw(f"p={raw}" if raw == reduced else f"p={raw}={reduced}")
                .check(f"Σp={'+'.join(_fr(x) for x in p)}={s}/{s}=1 ✓")
                .answer(ans).build())
    return "Normalize the weights to a probability vector p.", surface, ans, data, steps


def _b_cross_entropy(lane, rng):  # 37.2 CE with power-of-2 probs (exact)
    # n in {2,3} is not a weak signal, it is a THEOREM: the only exact dyadic
    # partition of 1 into 2 parts is {1/2,1/2}, and into 3 parts is
    # {1/2,1/4,1/4} -- Kraft equality has a unique multiset solution at that
    # size, so no amount of rerolling ever varies the printed probabilities.
    # Tuple length (n, directly countable in the question) was therefore a
    # constant-time oracle: n=2 forced CE=1 (measured 100% of non-edge n=2
    # draws, no log taken), n=3 forced CE=2 with prob 2/3. n=4 has exactly TWO
    # tree shapes (measured modal 49.8%) -- inside the conditional-scan noise
    # band, not a safe margin. Simulated n=5..9: modal share of the label's
    # exponent drops to 40/39/36/32/30% (200k-trial sim), which stays under
    # 50% even blended with the 15% edge lane. Floor moved to 5 to leave every
    # bucket a real margin instead of riding the boundary.
    n = rng.randint(5, 9)
    p = _dyadic(rng, n)
    rng.shuffle(p)
    label = rng.randrange(n)
    if lane == "edge":  # zero label prob
        p[label] = Fraction(0)
        # renormalize the rest is not needed; question states p with a 0 entry
        surface = f"p={_tup(p)}, label={label}"
        ans = "rejected:zero_label_probability"
        data = {"family": "ce_pow2", "p": [_pay(x) for x in p], "label": label}

        def steps(qs):
            return (Trace(qs).given(surface).goal("−log₂ p_label").route("cross_entropy")
                    .gate(f"p_{label}=0 ✗")
                    .check("CE undefined at p=0 ✗").answer(ans).build())
        return "Compute the cross-entropy −log₂ of the label probability.", surface, ans, data, steps

    e = _exp2(p[label])
    surface = f"p={_tup(p)}, label={label}"
    ans = str(e)
    data = {"family": "ce_pow2", "p": [_pay(x) for x in p], "label": label}

    def steps(qs):
        return (Trace(qs).given(surface).goal("−log₂ p_label").route("cross_entropy")
                .gate(f"p_{label}={_fr(p[label])}>0 ✓")
                .rw(f"{_fr(p[label])}=2^−{e}")
                .eval(f"−log₂ 2^−{e}={e}")
                .check(f"2^−{e}={_fr(p[label])} ✓")
                .answer(ans).build())
    return "Compute the cross-entropy −log₂ of the label probability.", surface, ans, data, steps


def _b_entropy(lane, rng):  # 37.3 dyadic entropy (exact)
    n = rng.randint(2, 4)
    p = _dyadic(rng, n)
    exps = [_exp2(x) for x in p]
    H = sum(pi * ei for pi, ei in zip(p, exps))
    surface = f"p={_tup(p)}"
    ans = _fr(H)
    data = {"family": "entropy_dyadic", "p": [_pay(x) for x in p]}
    terms = ", ".join(f"−log₂({_fr(pi)})={ei}" for pi, ei in zip(p, exps))
    hsum = "+".join(f"{_fr(pi)}·{ei}" for pi, ei in zip(p, exps))
    # Evaluate each pᵢ·(−log₂pᵢ) product first, THEN add the fractions, so no
    # line fuses n fraction products and an n-term fraction sum into one jump.
    hprod = "+".join(_fr(pi * ei) for pi, ei in zip(p, exps))

    def steps(qs):
        return (Trace(qs).given(surface).goal("H(p) bits").route("entropy")
                .gate(f"Σp={'+'.join(_fr(x) for x in p)}=1 ✓")
                .eval(terms)
                .rw(f"H={hsum}={hprod}")
                .rw(f"H={hprod}={ans}")
                .check(f"H={ans}≥0 ✓")
                .answer(ans).build())
    return "Compute the entropy H(p) in bits.", surface, ans, data, steps


def _b_kl(lane, rng):  # 37.4 KL with power-of-2 ratios (exact)
    # Sample p and q as INDEPENDENT dyadic distributions (both complete, all
    # entries 2^-k > 0), so log₂(p_i/q_i) stays an exact integer while D(p‖q)
    # varies. The old code set q = shuffle(p), which forced q≡p for n=2 (the
    # only size-2 dyadic dist is (1/2,1/2)) and gave a permutation-of-p for
    # n=3 — collapsing ~68% of outputs onto the constant answer D=0. Widening
    # n and decoupling q makes D=0 (identical distributions) a minority.
    n = rng.randint(3, 6)
    p = _dyadic(rng, n)
    q = _dyadic(rng, n)
    if lane == "edge":  # undefined: qi=0 where pi>0
        q = list(p)
        j = next((i for i, pi in enumerate(p) if pi > 0), 0)
        q[j] = Fraction(0)
        surface = f"p={_tup(p)}, q={_tup(q)}"
        ans = "rejected:undefined_kl"
        data = {"family": "kl_pow2", "p": [_pay(x) for x in p], "q": [_pay(x) for x in q]}

        def steps(qs):
            return (Trace(qs).given(surface).goal("D(p‖q)").route("kl")
                    .gate(f"q_{j}=0, p_{j}>0 ✗")
                    .check("KL undefined ✗").answer(ans).build())
        return "Compute the KL divergence D(p‖q) in bits.", surface, ans, data, steps

    ks = [_exp2(q[i]) - _exp2(p[i]) for i in range(n)]  # log2(p/q)
    D = sum(p[i] * ks[i] for i in range(n))
    surface = f"p={_tup(p)}, q={_tup(q)}"
    ans = _fr(D)
    data = {"family": "kl_pow2", "p": [_pay(x) for x in p], "q": [_pay(x) for x in q]}
    logterms = ",".join(_num(k) for k in ks)
    dsum = "+".join(f"{_fr(p[i])}·{_paren(ks[i])}" for i in range(n))
    # Evaluate each pᵢ·log₂(pᵢ/qᵢ) product first, THEN add the fractions, so a
    # 6-term fraction weighted sum is not one magic-jump line.
    dprod = _terms([p[i] * ks[i] for i in range(n)])

    def steps(qs):
        return (Trace(qs).given(surface).goal("D(p‖q)").route("kl")
                .gate("q_i>0 ∀i ✓")
                .eval(f"log₂(p/q)=({logterms})")
                .rw(f"D={dsum}={dprod}")
                .rw(f"D={dprod}={ans}")
                .check(f"D={ans}≥0 ✓" if D >= 0 else f"D={ans}")
                .answer(ans).build())
    return "Compute the KL divergence D(p‖q) in bits.", surface, ans, data, steps


def _b_covariance_matrix(lane, rng):  # 37.5 (exact, integer 2-feature data)
    """Covariance via the integer identity n²·Cov[i][j] = n·Σxᵢxⱼ − Σxᵢ·Σxⱼ.

    The previous trace emitted `means`, `Cov[0][0]` and `Cov[0][1]` and then
    produced the whole matrix in one `rw:` line -- so **Cov[1][1] was never
    computed anywhere**. It first appeared inside the answer. Nothing in the
    trace let a model derive it, and the `check:` line only restated symmetry,
    which holds by construction and verifies nothing.

    The centred formula also forced fraction arithmetic through every
    intermediate (x−x̄ is rational the moment n∤Σx). The identity used here
    keeps every intermediate an INTEGER until the single final division, which
    is both shorter and higher-signal, and derives all three distinct entries
    the same way instead of privileging two of them.
    """
    # n is FIXED at 3. Deriving all three entries honestly costs ~12 lines, and
    # a fourth row adds a term to each of the five summation lines: measured,
    # n=4 ran a 509-token median with 132/291 samples past the 512 training
    # ceiling. That ceiling truncates from the RIGHT, so those samples would
    # have lost the `<|A|>` block entirely -- and with it the 10-15x answer
    # weighting. Narrowing operand width first was tried and recovered almost
    # nothing (row count drives the length, not digit count), so the row count
    # is what gives. n=4 taught nothing n=3 does not: the identity is the same.
    m = 3
    data_rows = [[rng.randint(-5, 8), rng.randint(-5, 8)] for _ in range(m)]
    xs = [r[0] for r in data_rows]
    ys = [r[1] for r in data_rows]
    sx, sy = sum(xs), sum(ys)
    qxx = sum(x * x for x in xs)
    qyy = sum(y * y for y in ys)
    qxy = sum(x * y for x, y in zip(xs, ys))
    n2 = m * m
    c00 = Fraction(m * qxx - sx * sx, n2)
    c01 = Fraction(m * qxy - sx * sy, n2)
    c11 = Fraction(m * qyy - sy * sy, n2)
    cov = [[c00, c01], [c01, c11]]
    surface = f"data={xl.lit_matrix(data_rows)}, n={m}"
    ans = xl.lit_matrix(cov)
    data = {"family": "covariance_matrix", "data": [[str(v) for v in r] for r in data_rows]}

    # Integer numerators: n²·Cov[i][j]. Kept as integers so the PSD check below
    # compares small whole numbers instead of 5-digit fraction determinants.
    n00, n01, n11 = m * qxx - sx * sx, m * qxy - sx * sy, m * qyy - sy * sy

    def _entry(label, coeff_sum, prod_a, prod_b, numer, value, denom) -> str:
        inner = f"{m}·{_paren(coeff_sum)}−{_paren(prod_a)}·{_paren(prod_b)}"
        raw = f"{_num(numer)}/{n2}"
        reduced = _num(value)
        # Only show the reduction when there is one; `146/9=146/9` is a step
        # that transforms nothing.
        tail = raw if raw == reduced else f"{raw}={reduced}"
        return f"{label}=({inner})/{denom}={tail}"

    def steps(qs):
        return (Trace(qs, max_lines=12, strict_grounding=True)
                .given(surface).goal("Cov (÷n)").route("covariance")
                .eval(f"Σx={_terms(xs)}={_num(sx)}, Σy={_terms(ys)}={_num(sy)}")
                .eval(f"Σx²={'+'.join(_sq(x) for x in xs)}={qxx}, "
                      f"Σy²={'+'.join(_sq(y) for y in ys)}={qyy}")
                .eval(f"Σxy={_products(data_rows)}={_num(qxy)}")
                # The first entry divides by `m²` written out, which is what
                # grounds n² for the two that follow. Spelling the general
                # formula on its own line instead cost 46 tokens -- the
                # subscripts in `Σxᵢxⱼ` tokenize to three each -- for a rule the
                # three worked instances already show.
                .eval(_entry("Cov[0][0]", qxx, sx, sx, n00, c00, f"{m}²"))
                .eval(_entry("Cov[0][1]", qxy, sx, sy, n01, c01, n2))
                .eval(_entry("Cov[1][1]", qyy, sy, sy, n11, c11, n2))
                .rw(f"Cov={ans}")
                # Positive semidefiniteness is a real invariant of a covariance
                # matrix and is NOT implied by the construction, so unlike the
                # symmetry line it replaces, a wrong entry can fail it. Stated
                # on the integer numerators, where det≥0 ⟺ n01² ≤ n00·n11.
                .check(f"{_sq(n01)}={n01 * n01}≤{n00}·{n11}={n00 * n11} ✓")
                .answer(ans).build())
    return "Compute the 2×2 covariance matrix (÷n).", surface, ans, data, steps


def _b_standardization(lane, rng):  # 37.6 mean-centering
    if lane == "edge":
        v = [rng.randint(-5, 5)] * 3
        surface = f"values={xl.lit_vector(v)}"
        ans = "rejected:sigma_zero"
        data = {"family": "standardization", "values": [str(x) for x in v]}

        def steps(qs):
            return (Trace(qs).given(surface).goal("center values").route("standardize")
                    .eval(f"μ={_num(v[0])}")
                    .gate("σ²=0 ✗ → cannot standardize")
                    .check("variance=0 ✗").answer(ans).build())
        return "Center the values (subtract the mean).", surface, ans, data, steps
    v = [rng.randint(-6, 9) for _ in range(rng.randint(3, 4))]
    while len(set(v)) == 1:
        v = [rng.randint(-6, 9) for _ in range(3)]
    mean = Fraction(sum(v), len(v))
    centered = [Fraction(x) - mean for x in v]
    surface = f"values={xl.lit_vector(v)}"
    ans = xl.lit_vector(centered)
    data = {"family": "standardization", "values": [str(x) for x in v]}

    def steps(qs):
        return (Trace(qs).given(surface).goal("center values").route("standardize")
                .eval(f"μ=({_terms(v)})/{len(v)}={_fr(mean)}")
                .rw(f"v−μ={ans}")
                .check(f"Σ(v−μ)=0 ✓")
                .answer(ans).build())
    return "Center the values (subtract the mean).", surface, ans, data, steps


def _b_linear_regression(lane, rng):  # 37.7
    if lane == "edge":
        xs = [rng.randint(1, 5)] * 3
        ys = [rng.randint(0, 6) for _ in range(3)]
        surface = f"xs={xl.lit_vector(xs)}, ys={xl.lit_vector(ys)}, n={len(xs)}"
        ans = "rejected:denominator_zero"
        data = {"family": "linear_regression_1d", "x": [str(x) for x in xs], "y": [str(y) for y in ys]}

        def steps(qs):
            return (Trace(qs).given(surface).goal("slope, intercept").route("regression")
                    .eval(f"x̄={xs[0]}")
                    .gate("Σ(x−x̄)²=0 ✗")
                    .check("no unique fit ✗").answer(ans).build())
        return "Fit y=mx+c by least squares.", surface, ans, data, steps
    # Same integer route as 37.5: n·Σ(x−x̄)(y−ȳ) = n·Σxy − Σx·Σy and
    # n·Σ(x−x̄)² = n·Σx² − (Σx)², so the slope is a ratio of INTEGERS and the
    # trace never carries a rational through the intermediate steps.
    #
    # The line this replaces was `rw: m=−9/28, c=25/14` -- both the slope
    # division and the intercept formula c=ȳ−m·x̄ happened off-trace, so two of
    # the stage's three ideas were invisible and the answer was a pair of
    # values the model could only memorise.
    xs = sorted({rng.randint(-4, 6) for _ in range(3)})
    while len(xs) < 3:
        xs = sorted({rng.randint(-4, 6) for _ in range(4)})
    ys = [rng.randint(-5, 8) for _ in xs]
    n = len(xs)
    sx, sy = sum(xs), sum(ys)
    qxx = sum(x * x for x in xs)
    qxy = sum(x * y for x, y in zip(xs, ys))
    num = n * qxy - sx * sy
    den = n * qxx - sx * sx
    # The intercept gets the SAME shape as the slope: an integer numerator over
    # the SAME denominator. Solving the normal equations by Cramer's rule,
    #     m = (n·Σxy − Σx·Σy)/D,  c = (Σy·Σx² − Σx·Σxy)/D,  D = n·Σx² − (Σx)².
    #
    # What this replaces was measured on the live run at step 6,052,800, where
    # 37.7 was stalling: EVERY wrong holdout sample had a correct slope and a
    # wrong intercept, and the free-run generation probe put the failure at the
    # first digit of the numerator inside `c=(Σy−m·Σx)/n` (p=0.83 on the wrong
    # digit). That one `=` fused five operations -- fraction×integer, integer→
    # common denominator, subtract, ÷n, reduce -- and was the only fraction
    # arithmetic anywhere in the trace.
    #
    # Now `a·b−c·d` is the same pattern three times (num, cnum, den) and every
    # intermediate is an integer, so the whole derivation is integer arithmetic
    # until the two final fractions. Verified equal to the old formula on
    # 200,000 random instances; the certification oracle independently
    # recomputes via the mean-deviation form, so the two paths cross-check.
    cnum = sy * qxx - sx * qxy
    slope = Fraction(num, den)
    intercept = Fraction(cnum, den)
    # n is stated explicitly: the trace multiplies by it, and a literal the
    # question never shows is one the model has to guess.
    surface = f"xs={xl.lit_vector(xs)}, ys={xl.lit_vector(ys)}, n={n}"
    ans = f"slope={_fr(slope)},intercept={_fr(intercept)}"
    data = {"family": "linear_regression_1d", "x": [str(x) for x in xs], "y": [str(y) for y in ys]}

    def _ratio(numer, denom, value) -> str:
        raw = f"{_num(numer)}/{_num(denom)}"
        return raw if raw == _num(value) else f"{raw}={_num(value)}"

    def steps(qs):
        return (Trace(qs, max_lines=13, strict_grounding=True)
                .given(surface).goal("slope m, intercept c").route("regression")
                .eval(f"Σx={_terms(xs)}={_num(sx)}, Σy={_terms(ys)}={_num(sy)}")
                .eval(f"Σx²={'+'.join(_sq(x) for x in xs)}={qxx}, "
                      f"Σxy={'+'.join(f'{_paren(x)}·{_paren(y)}' for x, y in zip(xs, ys))}={_num(qxy)}")
                .eval(f"num={n}·{_paren(qxy)}−{_paren(sx)}·{_paren(sy)}="
                      f"{_num(n * qxy)}−{_num(sx * sy)}={_num(num)}")
                .eval(f"cnum={_paren(sy)}·{qxx}−{_paren(sx)}·{_paren(qxy)}="
                      f"{_num(sy * qxx)}{_signed(-sx * qxy)}={_num(cnum)}")
                .eval(f"den={n}·{qxx}−{_sq(sx)}={_num(n * qxx)}−{_num(sx * sx)}={_num(den)}")
                .gate(f"den={_num(den)}≠0 → ÷{_num(den)}")
                # One per line. Merging them onto `m=…, c=…` costs ~5 tokens
                # less but fails strict_grounding: `_produces` splits the
                # payload on `=`, and the comma leaves it a side of `5/38, c`
                # that is not built from known values, so a genuine reduction
                # reads as an uncomputed literal. The gate is right that the
                # merged form is harder to verify; it is not worth weakening a
                # corpus-wide check to save one step token here.
                .eval(f"m={_ratio(num, den, slope)}")
                .eval(f"c={_ratio(cnum, den, intercept)}")
                # Normal equation Σy = m·Σx + n·c, cleared of denominators:
                #     num·Σx + n·cnum = Σy·den
                # Integer-only, so it cannot be satisfied by the fraction
                # pattern-completion that made the old check worthless. The old
                # line ended `=Σy ✓` with Σy copyable from line 3, and the model
                # duly emitted `−39/86−765/86=−9 ✓` -- an arithmetically FALSE
                # equality stamped ✓, in all 5 observed failures. Here both
                # sides are fresh products and the right side is built from two
                # independently-derived quantities.
                .check(f"{_num(num)}·{_paren(sx)}+{n}·{_paren(cnum)}="
                       f"{_num(num * sx)}{_signed(n * cnum)}={_num(sy * den)}="
                       f"{_num(sy)}·{_num(den)} ✓")
                .answer(ans).build())
    return "Fit y=mx+c by least squares.", surface, ans, data, steps


def _b_least_squares_matrix(lane, rng):  # 37.8 single-column A
    col = [rng.randint(1, 5) for _ in range(3)]
    b = [rng.randint(-4, 6) for _ in range(3)]
    ata = sum(c * c for c in col)
    atb = sum(col[i] * b[i] for i in range(3))
    xhat = Fraction(atb, ata)
    surface = f"A={xl.lit_matrix([[c] for c in col])}, b={xl.lit_vector(b)}"
    ans = _fr(xhat)
    data = {"family": "least_squares_matrix", "A": [[str(c)] for c in col], "b": [str(x) for x in b]}

    def steps(qs):
        return (Trace(qs).given(surface).goal("x̂=(AᵀA)⁻¹Aᵀb").route("normal_eq")
                .eval(f"AᵀA={_products([(c, c) for c in col])}={ata}")
                .eval(f"Aᵀb={_products(list(zip(col, b)))}={_num(atb)}")
                .gate(f"AᵀA={ata}≠0 → ÷{ata}")
                .rw(f"x̂={_num(atb)}/{ata}={ans}")
                .check(f"AᵀA·x̂={_num(atb)} ✓")
                .answer(ans).build())
    return "Solve the least-squares normal equations (matrix form).", surface, ans, data, steps


def _b_loss_gradient(lane, rng):  # 37.9 chain rule L=(wx−y)²
    w = Fraction(rng.randint(-4, 4))
    x = Fraction(rng.randint(1, 5))
    y = Fraction(rng.randint(-4, 5))
    r = w * x - y
    grad = 2 * r * x
    surface = f"w={_fr(w)}, x={_fr(x)}, y={_fr(y)}, L=(wx−y)²"
    ans = _fr(grad)
    data = {"family": "chain_gradient", "w": _pay(w), "x": _pay(x), "y": _pay(y)}

    def steps(qs):
        return (Trace(qs).given(surface).goal("∂L/∂w").route("chain_rule")
                .rw("∂L/∂w=2(wx−y)·x")
                .eval(f"wx−y={_fr(w)}·{_fr(x)}−{_fr(y)}={_fr(r)}")
                .eval(f"2·{_fr(r)}·{_fr(x)}={ans}")
                .check(f"∂L/∂w={ans} ✓")
                .answer(ans).build())
    return "Compute ∂L/∂w for L=(wx−y)² (chain rule).", surface, ans, data, steps


def _b_regularization(lane, rng):  # 37.10
    w = [rng.randint(-6, 6) for _ in range(rng.randint(2, 3))]
    ld = rng.choice([2, 4, 10])
    lam = Fraction(1, ld)
    dot = sum(x * x for x in w)
    penalty = lam * dot
    grad = [2 * lam * x for x in w]
    surface = f"w={xl.lit_vector(w)}, λ=1/{ld}"
    ans = f"penalty={_fr(penalty)},grad={xl.lit_vector(grad)}"
    data = {"family": "l2_regularization", "weights": [str(x) for x in w], "lambda_": _pay(lam)}

    two_lam = 2 * lam

    def steps(qs):
        return (Trace(qs, max_lines=11, strict_grounding=True)
                .given(surface).goal("λ|w|², ∇").route("l2_reg")
                .eval(f"|w|²={_products([(x, x) for x in w])}={dot}")
                .rw(f"penalty=(1/{ld})·{dot}={_fr(penalty)}")
                .eval(f"2λ=2/{ld}={_fr(two_lam)}")
                # `∇=2λw=[…]` stated the rule and the result with every
                # per-component product missing, so the gradient vector was a
                # value to memorise rather than one to compute.
                .eval(f"∇=[{','.join(f'{_fr(two_lam)}·{_paren(x)}' for x in w)}]"
                      f"={xl.lit_vector(grad)}")
                .check(f"penalty={_fr(penalty)}≥0 ✓")
                .answer(ans).build())
    return "Compute the L2 penalty λ|w|² and its gradient.", surface, ans, data, steps


def _b_confusion_metrics(lane, rng):  # 37.11
    if lane == "edge":
        tp = fp = fn = 0
        tn = rng.randint(1, 6)
        surface = f"tp=0, fp=0, tn={tn}, fn=0"
        ans = "rejected:metric_denominator_zero"
        data = {"family": "confusion_metrics", "tp": 0, "fp": 0, "tn": tn, "fn": 0}

        def steps(qs):
            return (Trace(qs).given(surface).goal("acc, prec, rec, F1").route("confusion")
                    .gate("tp+fp=0 ✗")
                    .check("precision denominator zero ✗").answer(ans).build())
        return "Compute accuracy, precision, recall, and F1.", surface, ans, data, steps
    tp = rng.randint(1, 12)
    fp = rng.randint(0, 8)
    fn = rng.randint(0, 8)
    tn = rng.randint(0, 12)
    tot = tp + fp + tn + fn
    acc = Fraction(tp + tn, tot)
    prec = Fraction(tp, tp + fp)
    rec = Fraction(tp, tp + fn)
    f1 = Fraction(2 * tp, 2 * tp + fp + fn)
    surface = f"tp={tp}, fp={fp}, tn={tn}, fn={fn}"
    ans = f"accuracy={_fr(acc)},precision={_fr(prec)},recall={_fr(rec)},f1={_fr(f1)}"
    data = {"family": "confusion_metrics", "tp": tp, "fp": fp, "tn": tn, "fn": fn}

    def steps(qs):
        return (Trace(qs).given(surface).goal("acc, prec, rec, F1").route("confusion")
                .gate(f"tp+fp={tp + fp}≠0, tp+fn={tp + fn}≠0 ✓")
                .eval(f"acc=({tp}+{tn})/{tot}={_fr(acc)}")
                .eval(f"prec={tp}/{tp + fp}={_fr(prec)}, rec={tp}/{tp + fn}={_fr(rec)}")
                .eval(f"F1=2·{tp}/{2 * tp + fp + fn}={_fr(f1)}")
                .check(f"{_fr(min(prec, rec))}≤F1={_fr(f1)}≤{_fr(max(prec, rec))} ✓")
                .answer(ans).build())
    return "Compute accuracy, precision, recall, and F1.", surface, ans, data, steps


def _b_ml_assembly(lane, rng):  # 37.12 GENUINE 2-leaf: normalize + cross-entropy
    # n≥3: size-2 dyadic is uniquely (1/2,1/2), so n=2 collapses every output
    # onto the constant answer p=(1/2,1/2),ce=1 regardless of the label (both
    # entries equal ⇒ ce=1 always). It was ~half the mass. Widening n to 3–5
    # diversifies both the normalized vector and the label cross-entropy.
    n = rng.randint(3, 5)
    p = _dyadic(rng, n)
    m = max(_exp2(x) for x in p)
    w = [int(x * (2 ** m)) for x in p]  # integer weights, Σ=2^m
    s = sum(w)
    label = rng.randrange(n)
    e = _exp2(p[label])
    surface = f"w={_tup(w)}, label={label}"
    ans = f"p={_tup(p)},ce={e}"
    data = {"family": "ml_assembly", "w": w, "label": label, "leaves": ["L_p", "L_ce"], "answer": ans}

    def steps(qs):
        t = Trace(qs, max_lines=11).given(surface).goal("p=w/Σw, CE_label").route("assembly")
        return _two_leaf(
            t, "L_p", f"Σw={s} → p={_tup(p)}",
            "L_ce", f"p_{label}={_fr(p[label])}=2^−{e} → CE={e}",
            "ml_normalize", "ml_cross_entropy", ans)
    return "Assemble the normalized distribution p and the label cross-entropy.", surface, ans, data, steps


@dataclass(frozen=True, slots=True)
class _Spec:
    stage: str
    registry: str
    class_name: str
    title: str
    problem_type: str
    check_id: str
    builder: Callable


class _MLMathBase(ProblemGenerator):
    _spec: _Spec

    @property
    def stage(self) -> str:
        return self._spec.stage

    @property
    def domain(self) -> Domain:
        return Domain.COMBINATORICS if self._spec.stage == "37.11" else Domain.ALGEBRA

    @property
    def problem_types(self) -> list[str]:
        return [self._spec.problem_type, *_CASE_TYPES]

    def generate_reasoning(self, problem_data):
        return ()

    def generate(self, problem_type: Optional[str] = None, difficulty: float = 1.0,
                 *, max_digits=None, min_digits=None, **kwargs) -> Problem:
        # Honor an explicit seed= when the loader has not supplied _rng
        # (production passes _rng; the builders draw n/p/q from rng).
        rng = kwargs.get("_rng")
        if rng is None:
            seed = kwargs.get("seed")
            rng = random.Random(seed) if seed is not None else random
        if problem_type is None:
            lane = "edge" if rng.random() < _EDGE_WEIGHT else "standard"
        elif problem_type in _CASE_TYPES:
            lane = "edge"
        elif problem_type == self._spec.problem_type:
            lane = "standard"
        else:
            raise ValueError(f"unsupported problem_type {problem_type!r}; expected {self.problem_types!r}")
        q_core, surface, answer, data, steps_fn = self._spec.builder(lane, rng)
        question = _spin(q_core, surface, self._spec.title, lane, rng)
        steps = steps_fn(question)
        payload = _payload({**data, "answer": answer, "stage": self._spec.stage})
        return Problem(
            question_template=question,
            steps=steps,
            answer=answer,
            stage=self._spec.stage,
            domain=self.domain,
            problem_type=self._spec.problem_type if lane != "edge" else f"{self._spec.problem_type}_edge",
            difficulty=difficulty,
            symbolic_answer=answer,
            cert_payload=payload,
        )


_SPECS: tuple[_Spec, ...] = (
    _Spec("37.1", "stage37_softmax_37_1", "Stage37SoftmaxGenerator", "Logits and Softmax", "stage37_softmax", "ml_softmax", _b_softmax),
    _Spec("37.2", "stage37_cross_entropy_37_2", "Stage37CrossEntropyGenerator", "Cross Entropy", "stage37_cross_entropy", "ml_cross_entropy", _b_cross_entropy),
    _Spec("37.3", "stage37_entropy_37_3", "Stage37EntropyGenerator", "Entropy", "stage37_entropy", "ml_entropy", _b_entropy),
    _Spec("37.4", "stage37_kl_divergence_37_4", "Stage37KLDivergenceGenerator", "KL Divergence", "stage37_kl_divergence", "ml_kl_divergence", _b_kl),
    _Spec("37.5", "stage37_covariance_matrix_37_5", "Stage37CovarianceMatrixGenerator", "Covariance Matrix", "stage37_covariance_matrix", "ml_covariance_matrix", _b_covariance_matrix),
    _Spec("37.6", "stage37_standardization_37_6", "Stage37StandardizationGenerator", "Correlation and Standardization", "stage37_standardization", "ml_standardization", _b_standardization),
    _Spec("37.7", "stage37_linear_regression_37_7", "Stage37LinearRegressionGenerator", "Linear Regression One Variable", "stage37_linear_regression", "ml_linear_regression", _b_linear_regression),
    _Spec("37.8", "stage37_least_squares_matrix_37_8", "Stage37LeastSquaresMatrixGenerator", "Least Squares Matrix Form", "stage37_least_squares_matrix", "ml_least_squares_matrix", _b_least_squares_matrix),
    _Spec("37.9", "stage37_loss_gradient_37_9", "Stage37LossGradientGenerator", "Simple Loss Gradients", "stage37_loss_gradient", "ml_loss_gradient", _b_loss_gradient),
    _Spec("37.10", "stage37_regularization_37_10", "Stage37RegularizationGenerator", "Regularization", "stage37_regularization", "ml_regularization", _b_regularization),
    _Spec("37.11", "stage37_confusion_metrics_37_11", "Stage37ConfusionMetricsGenerator", "Confusion Matrix Metrics", "stage37_confusion_metrics", "ml_confusion_metrics", _b_confusion_metrics),
    _Spec("37.12", "stage37_ml_assembly_37_12", "Stage37MLAssemblyGenerator", "ML Math Assembly", "stage37_ml_assembly", "ml_math_assembly", _b_ml_assembly),
)


def _register(spec: _Spec) -> None:
    cls = type(spec.class_name, (_MLMathBase,), {"_spec": spec})
    GeneratorRegistry.register(spec.registry)(cls)
    globals()[spec.class_name] = cls
    __all__.append(spec.class_name)


for _spec in _SPECS:
    _register(_spec)
