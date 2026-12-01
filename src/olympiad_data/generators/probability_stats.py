"""Stage 31 probability and statistics generators.

Rewritten under the 2026-07-19 teens-band trace grammar
(.agents/notes/archived/ai-notes/07-19-2026/Teens-Trace-Grammar/band_C/F31-probability-stats.md):

- Every substage SAMPLES its data from ``rng`` ranges (the old six-fixed-
  dataset lookup table is gone), so answers/traces/questions are diverse.
- Traces are built through :class:`~olympiad_data.generators.trace_dsl.Trace`
  and show the computation (``eval``/``rw``/``gate``), so the answer is a
  consequence, not a magic jump.
- The base64 verifier blob is OFF the supervised trace: it travels on
  ``Problem.cert_payload`` for the certification oracle only.
- Verdict/undefined/reject answers survive only where both outcomes are
  reachable and the trace exhibits the deciding computation.

The question states every value the trace consumes (``trace_dsl`` groundedness
throws otherwise); only phrasing is spun.
"""

from __future__ import annotations

import base64
import json
import random
from dataclasses import dataclass
from fractions import Fraction
from typing import Callable, Optional

from olympiad_data.generators.trace_ops_assembly import append_two_leaf as _two_leaf
from olympiad_data.core.exact_finite import (
    binomial_probability,
    covariance,
    finite_mean,
    finite_median,
    finite_modes,
    finite_variance,
    fraction_text,
    geometric_probability,
)
from olympiad_data.core.types import Domain
from olympiad_data.generators.base import Problem, ProblemGenerator, ReasoningStep
from olympiad_data.generators.registry import GeneratorRegistry
from olympiad_data.generators.trace_dsl import Trace

__all__: list[str] = []

# Interface-compatible case tokens. Any of these (as an explicit
# ``problem_type``) selects the substage's edge/reject/undefined lane; the base
# spec token selects the standard lane. With ``problem_type=None`` the lane is
# rng-sampled (edge weight ~12%).
_CASE_TYPES = ("edge", "zero", "full", "boundary", "wide")
_EDGE_WEIGHT = 0.12


def _payload(data: dict[str, object]) -> str:
    raw = json.dumps(data, sort_keys=True, separators=(",", ":")).encode("utf-8")
    return "b64:" + base64.urlsafe_b64encode(raw).decode("ascii")


def _L(xs) -> str:
    return "[" + ",".join(str(x) for x in xs) + "]"


def _frac_rw(lhs: str, num: int, den: int) -> tuple[str, str]:
    """Return (answer_text, rw_rhs) showing reduction as one transformation."""
    frac = Fraction(num, den)
    answer = fraction_text(frac)
    raw = f"{num}/{den}"
    rhs = answer if raw == answer else f"{raw}={answer}"
    return answer, f"{lhs}={rhs}"


def _spin_question(q_core: str, surface: str, title: str, lane: str, rng: random.Random) -> str:
    subject = title[:1].lower() + title[1:]
    # Every variant ENDS with the (data-bearing) surface so the trailing text
    # varies per sample — the question never collapses to a generic suffix, and
    # the model always sees the numbers it must consume in a varied position.
    variants = [
        f"{q_core} Data: {surface}.",
        f"{title}. {q_core} Setup: {surface}.",
        f"Solve this {subject}. Values: {surface}.",
        f"{q_core} Here the finite data is {surface}.",
        f"Task ({subject}): {q_core} Given {surface}.",
        f"Work the exact finite case. {q_core} Data: {surface}.",
        f"{q_core} Use the stated ledger: {surface}.",
        f"Compute exactly for this {subject}. Inputs: {surface}.",
    ]
    if lane == "edge":
        variants += [
            f"Edge case — {q_core} Check the data: {surface}.",
            f"Degenerate {subject}: {q_core} Ledger: {surface}.",
        ]
    return rng.choice(variants)


# --------------------------------------------------------------------------
# Per-substage samplers. Each returns (q_core, surface, answer, data, steps_fn)
# where steps_fn(question) -> tuple[ReasoningStep, ...] built through Trace.
# --------------------------------------------------------------------------

def _distinct(rng: random.Random, n: int, lo: int = 1, hi: int = 20) -> list[int]:
    return sorted(rng.sample(range(lo, hi + 1), n))


def _s1(lane, rng):  # 31.1 finite probability
    if lane == "edge":  # reject: A carries an outsider
        n = rng.randint(4, 8)
        space = _distinct(rng, n)
        k = rng.randint(1, n - 1)
        a = sorted(rng.sample(space, k))
        outsider = rng.choice([v for v in range(1, 30) if v not in space])
        a2 = sorted(a + [outsider])
        surface = f"Ω={_L(space)}; A={_L(a2)}"
        data = {"family": "finite_probability", "sample_space": space, "favorable": a2}
        answer = "rejected:not_event"

        def steps(q):
            return (
                Trace(q).given(surface).goal("P(A)")
                .route("finite_prob")
                .gate(f"{outsider}∈Ω? {_L(space)}∌{outsider} ✗")
                .check(f"{outsider}∉Ω ✓")
                .answer(answer).build()
            )
        return "Compute the probability of event A within sample space Ω.", surface, answer, data, steps

    n = rng.randint(4, 10)
    space = _distinct(rng, n)
    k = rng.randint(1, n - 1)
    a = sorted(rng.sample(space, k))
    surface = f"Ω={_L(space)}; A={_L(a)}"
    data = {"family": "finite_probability", "sample_space": space, "favorable": a}
    answer, rw = _frac_rw("P(A)", k, n)

    def steps(q):
        return (
            Trace(q).given(surface).goal("P(A)")
            .route("finite_prob")
            .gate("A⊆Ω ✓")
            .eval(f"|Ω|={n}")
            .eval(f"|A|={k}")
            .rw(rw)
            .check(f"0≤{answer}≤1 ✓")
            .answer(answer).build()
        )
    return "Compute the probability of event A within sample space Ω.", surface, answer, data, steps


def _s2(lane, rng):  # 31.2 union
    n = rng.randint(8, 20)
    a = rng.randint(1, n)
    b = rng.randint(1, n)
    lo = max(0, a + b - n)
    hi = min(a, b)
    overlap = rng.randint(lo, hi)
    u = a + b - overlap
    surface = f"|Ω|={n}; |A|={a}; |B|={b}; |A∩B|={overlap}"
    data = {"family": "union_probability", "total": n, "a": a, "b": b, "overlap": overlap}
    answer, rw = _frac_rw("P(A∪B)", u, n)

    def steps(q):
        return (
            Trace(q).given(surface).goal("P(A∪B)")
            .route("union")
            .gate(f"{overlap}≤min({a},{b}) ✓")
            .eval(f"|A∪B|={a}+{b}−{overlap}={u}")
            .gate(f"{u}≤{n} ✓")
            .rw(rw)
            .check(f"0≤{answer}≤1 ✓")
            .answer(answer).build()
        )
    return "Compute P(A∪B) from the finite event counts.", surface, answer, data, steps


def _s3(lane, rng):  # 31.3 conditional (undefined lane when |B|=0)
    if lane == "edge":
        surface = "|A∩B|=0; |B|=0"
        data = {"family": "conditional_probability", "event": [], "condition": []}
        answer = "undefined"

        def steps(q):
            return (
                Trace(q).given(surface).goal("P(A|B)")
            .route("conditional")
                .gate("|B|=0 ✗ → ÷0 undefined")
                .check("|B|=0 → P(A|B) undefined ✓")
                .answer(answer).build()
            )
        return "Compute the conditional probability P(A|B).", surface, answer, data, steps

    b = rng.randint(2, 12)
    i = rng.randint(1, b)
    # Represent as concrete disjoint-ish sets so the oracle recomputes exactly.
    condition = list(range(1, b + 1))
    event = list(range(1, i + 1))
    surface = f"|A∩B|={i}; |B|={b}"
    data = {"family": "conditional_probability", "event": event, "condition": condition}
    answer, rw = _frac_rw("P(A|B)", i, b)

    def steps(q):
        return (
            Trace(q).given(surface).goal("P(A|B)")
            .route("conditional")
            .gate(f"|B|={b}≠0 → ÷{b}")
            .rw(rw)
            .check(f"{i}≤{b} ✓")
            .answer(answer).build()
        )
    return "Compute the conditional probability P(A|B).", surface, answer, data, steps


def _s4(lane, rng):  # 31.4 Bayes (undefined when denom=0)
    if lane == "edge":
        p = [rng.randint(1, 4), rng.randint(1, 4)]
        likelihood = [0, 0]
        surface = f"prior={_L(p)}; likelihood={_L(likelihood)}"
        data = {"family": "bayes_update", "prior_weights": p, "likelihood_weights": likelihood, "target": 0}
        answer = "undefined"

        def steps(q):
            return (
                Trace(q).given(surface).goal("P(A∣D)")
            .route("bayes")
                .eval(f"w_A={p[0]}×0=0")
                .eval(f"w_B={p[1]}×0=0")
                .eval("denom=0+0=0")
                .gate("denom=0 ✗ → undefined")
                .check("denom=0 → P(A∣D) undefined ✓")
                .answer(answer).build()
            )
        return "Compute the finite Bayes posterior P(A∣D) for hypothesis A.", surface, answer, data, steps

    p = [rng.randint(1, 5), rng.randint(1, 5)]
    likelihood = [rng.randint(1, 5), rng.randint(1, 5)]
    wa = p[0] * likelihood[0]
    wb = p[1] * likelihood[1]
    denom = wa + wb
    surface = f"prior={_L(p)}; likelihood={_L(likelihood)}"
    data = {"family": "bayes_update", "prior_weights": p, "likelihood_weights": likelihood, "target": 0}
    answer, rw = _frac_rw("P(A∣D)", wa, denom)

    def steps(q):
        return (
            Trace(q).given(surface).goal("P(A∣D)")
            .route("bayes")
            .eval(f"w_A={p[0]}×{likelihood[0]}={wa}")
            .eval(f"w_B={p[1]}×{likelihood[1]}={wb}")
            .eval(f"denom={wa}+{wb}={denom}")
            .gate(f"denom={denom}≠0 → ÷{denom}")
            .rw(rw)
            .check(f"{wa}/{denom}+{wb}/{denom}={denom}/{denom}=1 ✓")
            .answer(answer).build()
        )
    return "Compute the finite Bayes posterior P(A∣D) for hypothesis A.", surface, answer, data, steps


def _s5(lane, rng):  # 31.5 independence (constructed ~50/50)
    # Decide the verdict FIRST, then build a joint table that genuinely has it.
    # Factor |Ω|=n=p·q and take a=p·ka, b=q·kb so that P(A)P(B)=ka·kb/n is an
    # EXACT count i0=ka·kb: the independent instance is i=i0 (i0·n=a·b), the
    # dependent instance is any other feasible intersection. i0 always lies in
    # [max(0,a+b−n), min(a,b)] since (n−a)(n−b)≥0 and ka≤q, kb≤p.
    p = rng.randint(2, 4)
    q = rng.randint(2, 4)
    n = p * q
    ka = rng.randint(1, q - 1)
    kb = rng.randint(1, p - 1)
    a = p * ka
    b = q * kb
    lo = max(0, a + b - n)
    hi = min(a, b)
    i0 = ka * kb  # unique intersection making A⊥B: i0/n = (a/n)(b/n)
    want_independent = rng.random() < 0.5
    alts = [v for v in range(lo, hi + 1) if v != i0]
    if want_independent or not alts:
        i = i0
    else:
        i = rng.choice(alts)
    pa_pb = Fraction(a, n) * Fraction(b, n)
    pab = Fraction(i, n)
    indep = pa_pb == pab
    answer = "independent" if indep else "dependent"
    surface = f"|Ω|={n}; |A|={a}; |B|={b}; |A∩B|={i}"
    data = {"family": "independence", "total": n, "a": a, "b": b, "intersection": i}
    mark = "✓" if indep else "✗"

    def steps(q):
        return (
            Trace(q).given(surface).goal("A⊥B?")
            .route("independence")
            .eval(f"P(A)P(B)={a}/{n}×{b}/{n}={fraction_text(pa_pb)}")
            .eval(f"P(A∩B)={i}/{n}={fraction_text(pab)}")
            .eq_iff(f"A⊥B ← {fraction_text(pa_pb)}={fraction_text(pab)} {mark}")
            .check(f"{i}≤min({a},{b}) ✓")
            .answer(answer).build()
        )
    return "Decide whether the two finite events A and B are independent.", surface, answer, data, steps


def _s6(lane, rng):  # 31.6 expectation
    m = rng.randint(2, 3)
    values = [rng.randint(-5, 9) for _ in range(m)]
    weights = [rng.randint(1, 5) for _ in range(m)]
    num = sum(v * w for v, w in zip(values, weights))
    den = sum(weights)
    surface = f"values={_L(values)}; weights={_L(weights)}"
    data = {"family": "expectation", "values": values, "weights": weights}
    answer, rw = _frac_rw("E", num, den)
    num_expr = "+".join(f"{v}×{w}" for v, w in zip(values, weights))
    den_expr = "+".join(str(w) for w in weights)

    def steps(q):
        return (
            Trace(q).given(surface).goal("E")
            .route("expectation")
            .eval(f"Σwv={num_expr}={num}")
            .eval(f"Σw={den_expr}={den}")
            .gate(f"Σw={den}>0 → ÷{den}")
            .rw(rw)
            .check(f"E=Σwv/Σw={answer} ✓")
            .answer(answer).build()
        )
    return "Compute the expectation E of the finite weighted distribution.", surface, answer, data, steps


def _s7(lane, rng):  # 31.7 variance
    values = [rng.randint(0, 9) for _ in range(3)]
    while len(set(values)) == 1:
        values = [rng.randint(0, 9) for _ in range(3)]
    n = len(values)
    total = sum(values)
    mean = Fraction(total, n)
    sq = [(Fraction(v) - mean) ** 2 for v in values]
    ssum = sum(sq)
    var = ssum / n
    surface = f"values={_L(values)}"
    data = {"family": "variance", "values": values}
    answer = fraction_text(var)
    sq_txt = ", ".join(f"({v}−{fraction_text(mean)})²={fraction_text(s)}" for v, s in zip(values, sq))

    def steps(q):
        return (
            Trace(q).given(surface).goal("Var")
            .route("variance")
            .eval(f"μ=({'+'.join(str(v) for v in values)})/{n}={fraction_text(mean)}")
            .eval(sq_txt)
            .eval(f"Σ={fraction_text(ssum)}")
            .rw(f"Var={fraction_text(ssum)}÷{n}={answer}")
            .check(f"Var={answer}≥0 ✓")
            .answer(answer).build()
        )
    return "Compute the exact population variance of the finite list.", surface, answer, data, steps


def _s8(lane, rng):  # 31.8 binomial
    n = rng.randint(3, 8)
    k = rng.randint(1, n - 1)
    pd = rng.choice([2, 3, 4, 5])
    pn = rng.randint(1, pd - 1)
    p = Fraction(pn, pd)
    prob = binomial_probability(n, k, p)
    from math import comb
    c = comb(n, k)
    pk = p ** k
    qk = (1 - p) ** (n - k)
    surface = f"n={n}; k={k}; p={pn}/{pd}"
    data = {"family": "binomial", "n": n, "k": k, "p": f"{pn}/{pd}"}
    answer = fraction_text(prob)

    def steps(q):
        return (
            Trace(q).given(surface).goal("P(X=k)")
            .route("binomial")
            .eval(f"\\binom{{{n}}}{{{k}}}={c}")
            .eval(f"({pn}/{pd})^{k}={fraction_text(pk)}")
            .eval(f"(1−{pn}/{pd})^{n - k}={fraction_text(qk)}")
            .rw(f"P={c}×{fraction_text(pk)}×{fraction_text(qk)}={answer}")
            .check(f"0≤{answer}≤1 ✓")
            .answer(answer).build()
        )
    return "Compute the exact binomial probability P(X=k).", surface, answer, data, steps


def _s9(lane, rng):  # 31.9 geometric
    k = rng.randint(2, 5)
    pd = rng.choice([2, 3, 4, 5])
    pn = rng.randint(1, pd - 1)
    p = Fraction(pn, pd)
    prob = geometric_probability(k, p)
    qk = (1 - p) ** (k - 1)
    surface = f"k={k}; p={pn}/{pd}"
    data = {"family": "geometric", "k": k, "p": f"{pn}/{pd}"}
    answer = fraction_text(prob)

    def steps(q):
        return (
            Trace(q).given(surface).goal("P(X=k)")
            .route("geometric")
            .eval(f"(1−{pn}/{pd})^{k - 1}={fraction_text(qk)}")
            .rw(f"P={fraction_text(qk)}×{pn}/{pd}={answer}")
            .check(f"0≤{answer}≤1 ✓")
            .answer(answer).build()
        )
    return "Compute the first-success geometric probability P(X=k).", surface, answer, data, steps


def _s10(lane, rng):  # 31.10 descriptive statistics
    values = [rng.randint(0, 12) for _ in range(rng.randint(4, 6))]
    ordered = sorted(values)
    mean = finite_mean(values)
    median = finite_median(values)
    modes = finite_modes(values)
    rng_span = max(values) - min(values)
    surface = f"values={_L(values)}"
    data = {"family": "descriptive_stats", "values": values}
    answer = (
        f"mean={fraction_text(mean)};median={fraction_text(median)};"
        f"mode={','.join(str(v) for v in modes)};range={rng_span}"
    )

    def steps(q):
        return (
            Trace(q).given(surface).goal("mean;median;mode;range")
            .route("descriptive")
            .eval(f"sorted={_L(ordered)}")
            .eval(f"mean=({'+'.join(str(v) for v in values)})/{len(values)}={fraction_text(mean)}")
            .eval(f"median={fraction_text(median)}")
            .eval(f"mode={','.join(str(v) for v in modes)}; range={max(values)}−{min(values)}={rng_span}")
            .check(f"min≤median≤max: {min(values)}≤{fraction_text(median)}≤{max(values)} ✓")
            .answer(answer).build()
        )
    return "Compute the mean, median, mode, and range of the finite list.", surface, answer, data, steps


def _s11(lane, rng):  # 31.11 z-score (undefined when σ=0)
    if lane == "edge":
        x = rng.randint(1, 12)
        surface = f"x={x}; μ={x}; σ=0"
        data = {"family": "z_score", "x": x, "mu": x, "sigma": 0}
        answer = "undefined"

        def steps(q):
            return (
                Trace(q).given(surface).goal("z")
            .route("z_score")
                .gate("σ=0 ✗ → ÷0 undefined")
                .check("σ=0 → z undefined ✓")
                .answer(answer).build()
            )
        return "Compute the z-score z=(x−μ)/σ.", surface, answer, data, steps

    sigma = rng.randint(1, 6)
    mu = rng.randint(0, 12)
    d = rng.randint(-8, 8)
    x = mu + d
    surface = f"x={x}; μ={mu}; σ={sigma}"
    data = {"family": "z_score", "x": x, "mu": mu, "sigma": sigma}
    answer, rw = _frac_rw("z", d, sigma)

    def steps(q):
        return (
            Trace(q).given(surface).goal("z")
            .route("z_score")
            .gate(f"σ={sigma}≠0 → ÷{sigma}")
            .eval(f"x−μ={x}−{mu}={d}")
            .rw(rw)
            .check(f"z=(x−μ)/σ={answer} ✓")
            .answer(answer).build()
        )
    return "Compute the z-score z=(x−μ)/σ.", surface, answer, data, steps


def _s12(lane, rng):  # 31.12 confidence interval endpoints
    center = rng.randint(-20, 40)
    margin = rng.randint(1, 15)
    lo = center - margin
    hi = center + margin
    surface = f"center={center}; margin={margin}"
    data = {"family": "confidence_interval", "center": center, "margin": margin}
    answer = f"[{lo},{hi}]"

    def steps(q):
        return (
            Trace(q).given(surface).goal("CI")
            .route("ci")
            .gate(f"margin={margin}≥0 ✓")
            .eval(f"lo={center}−{margin}={lo}")
            .eval(f"hi={center}+{margin}={hi}")
            .rw(f"CI=[{lo},{hi}]")
            .check(f"{lo}≤{hi} ✓")
            .answer(answer).build()
        )
    return "Compute the confidence-interval endpoints from center and margin.", surface, answer, data, steps


def _s13(lane, rng):  # 31.13 hypothesis decision (cross-multiplication)
    pd = rng.choice([10, 20, 25, 50, 100])
    pn = rng.randint(1, pd)
    ad = rng.choice([10, 20, 25])
    an = rng.randint(1, ad)
    p = Fraction(pn, pd)
    alpha = Fraction(an, ad)
    reject = p <= alpha
    answer = "reject" if reject else "fail_to_reject"
    left = pn * ad
    right = an * pd
    surface = f"p={pn}/{pd}; α={an}/{ad}"
    data = {"family": "hypothesis_decision", "p_value": f"{pn}/{pd}", "alpha": f"{an}/{ad}"}
    mark = "✓" if reject else "✗"

    def steps(q):
        return (
            Trace(q).given(surface).goal("p≤α?")
            .route("hypothesis")
            .rw(f"{pn}/{pd}≤{an}/{ad} ⟺ {pn}×{ad}≤{an}×{pd}")
            .eval(f"{pn}×{ad}={left}, {an}×{pd}={right}")
            .check(f"{left}≤{right} {mark}")
            .answer(answer).build()
        )
    return "Compare the p-value to the significance threshold α.", surface, answer, data, steps


def _s14(lane, rng):  # 31.14 covariance
    m = 3
    xs = [rng.randint(0, 8) for _ in range(m)]
    ys = [rng.randint(0, 8) for _ in range(m)]
    mx = finite_mean(xs)
    my = finite_mean(ys)
    prods = [(Fraction(x) - mx) * (Fraction(y) - my) for x, y in zip(xs, ys)]
    ssum = sum(prods)
    cov = ssum / m
    surface = f"xs={_L(xs)}; ys={_L(ys)}"
    data = {"family": "covariance", "xs": xs, "ys": ys}
    answer = f"covariance={fraction_text(cov)}"
    prod_txt = ", ".join(
        f"({x}−{fraction_text(mx)})({y}−{fraction_text(my)})={fraction_text(pr)}"
        for x, y, pr in zip(xs, ys, prods)
    )

    def steps(q):
        return (
            Trace(q).given(surface).goal("Cov(x,y)")
            .route("covariance")
            .eval(f"x̄={sum(xs)}/{m}={fraction_text(mx)}, ȳ={sum(ys)}/{m}={fraction_text(my)}")
            .eval(prod_txt)
            .eval(f"Σ={fraction_text(ssum)}")
            .rw(f"Cov={fraction_text(ssum)}÷{m}={fraction_text(cov)}")
            .check(f"Cov=Σ/{m}={fraction_text(cov)} ✓")
            .answer(answer).build()
        )
    return "Compute the exact covariance Cov(x,y) of the paired sample.", surface, answer, data, steps


def _s15(lane, rng):  # 31.15 GENUINE 2-leaf assembly (honest C3): P(A) + P(Aᶜ)
    n = rng.randint(4, 10)
    space = _distinct(rng, n)
    k = rng.randint(1, n - 1)
    a = sorted(rng.sample(space, k))
    pa = fraction_text(Fraction(k, n))
    pac = fraction_text(Fraction(n - k, n))
    surface = f"Ω={_L(space)}; A={_L(a)}"
    ans = f"P(A)={pa},P(Ac)={pac}"
    data = {"family": "prob_assembly", "sample_space": space, "favorable": a,
            "leaves": ["L_pa", "L_pac"], "answer": ans}

    def steps(q):
        t = Trace(q, max_lines=11).given(surface).goal("P(A), P(Aᶜ)").route("assembly")
        return _two_leaf(
            # Counts and probabilities on separate links: `|A|=2/|Ω|=6` and
            # `|Aᶜ|=6−2=4/6` each read as one false equation (Q-DSL W1, 2026-11-06).
            t, "L_pa", f"|A|={k}, |Ω|={n} → P(A)={k}/{n}" + ("" if pa == f"{k}/{n}" else f"={pa}"),
            "L_pac", f"|Aᶜ|={n}−{k}={n - k} → P(Aᶜ)={n - k}/{n}" + ("" if pac == f"{n - k}/{n}" else f"={pac}"),
            "prob_event", "prob_complement", ans)
    return "Assemble P(A) and P(Aᶜ) for the finite sample space.", surface, ans, data, steps


_BUILDERS: dict[str, Callable] = {
    "31.1": _s1, "31.2": _s2, "31.3": _s3, "31.4": _s4, "31.5": _s5,
    "31.6": _s6, "31.7": _s7, "31.8": _s8, "31.9": _s9, "31.10": _s10,
    "31.11": _s11, "31.12": _s12, "31.13": _s13, "31.14": _s14, "31.15": _s15,
}


@dataclass(frozen=True, slots=True)
class _Spec:
    stage: str
    registry: str
    class_name: str
    title: str
    problem_type: str


class _Stage31Base(ProblemGenerator):
    _spec: _Spec

    @property
    def stage(self) -> str:
        return self._spec.stage

    @property
    def domain(self) -> Domain:
        return Domain.COMBINATORICS

    @property
    def problem_types(self) -> list[str]:
        return [self._spec.problem_type, *_CASE_TYPES]

    def generate_reasoning(self, problem_data):
        return ()

    def generate(
        self,
        problem_type: Optional[str] = None,
        difficulty: float = 1.0,
        *,
        max_digits=None,
        min_digits=None,
        **kwargs,
    ) -> Problem:
        rng = kwargs.get("_rng", random)
        if problem_type is None:
            lane = "edge" if rng.random() < _EDGE_WEIGHT else "standard"
        elif problem_type in _CASE_TYPES:
            lane = "edge"
        elif problem_type == self._spec.problem_type:
            lane = "standard"
        else:
            raise ValueError(
                f"unsupported problem_type {problem_type!r}; expected {self.problem_types!r}"
            )
        builder = _BUILDERS[self._spec.stage]
        q_core, surface, answer, data, steps_fn = builder(lane, rng)
        question = _spin_question(q_core, surface, self._spec.title, lane, rng)
        steps = steps_fn(question)
        payload = _payload({**data, "answer": answer, "stage": self._spec.stage})
        return Problem(
            question_template=question,
            steps=steps,
            answer=answer,
            stage=self._spec.stage,
            domain=Domain.COMBINATORICS,
            problem_type=self._spec.problem_type,
            difficulty=difficulty,
            symbolic_answer=answer,
            cert_payload=payload,
        )


_SPECS = (
    _Spec("31.1", "probability_stats_31_1", "FiniteSampleSpaceProbabilityGenerator", "finite sample-space probability", "finite_sample_space_probability"),
    _Spec("31.2", "probability_stats_31_2", "UnionProbabilityGenerator", "union probability", "union_probability"),
    _Spec("31.3", "probability_stats_31_3", "ConditionalProbabilityGenerator", "conditional probability", "conditional_probability"),
    _Spec("31.4", "probability_stats_31_4", "BayesUpdateGenerator", "Bayes update", "bayes_update"),
    _Spec("31.5", "probability_stats_31_5", "EventIndependenceGenerator", "event independence", "event_independence"),
    _Spec("31.6", "probability_stats_31_6", "ExpectationIndicatorGenerator", "expectation", "expectation_indicator_sum"),
    _Spec("31.7", "probability_stats_31_7", "VarianceGenerator", "variance", "variance_exact"),
    _Spec("31.8", "probability_stats_31_8", "BinomialDistributionGenerator", "binomial distribution", "binomial_distribution"),
    _Spec("31.9", "probability_stats_31_9", "GeometricDistributionGenerator", "geometric distribution", "geometric_distribution_lite"),
    _Spec("31.10", "probability_stats_31_10", "DescriptiveStatisticsGenerator", "descriptive statistics", "descriptive_statistics"),
    _Spec("31.11", "probability_stats_31_11", "ZScoreGenerator", "z-score", "z_score_normalization"),
    _Spec("31.12", "probability_stats_31_12", "ConfidenceIntervalArithmeticGenerator", "confidence interval arithmetic", "confidence_interval_arithmetic"),
    _Spec("31.13", "probability_stats_31_13", "HypothesisDecisionGenerator", "hypothesis-test arithmetic", "hypothesis_test_arithmetic"),
    _Spec("31.14", "probability_stats_31_14", "CorrelationCovarianceGenerator", "covariance", "correlation_covariance"),
    _Spec("31.15", "probability_stats_31_15", "ProbabilityStatsAssemblyGenerator", "probability/statistics assembly", "probability_stats_proof_assembly"),
)


def _register(spec: _Spec) -> None:
    cls = type(
        spec.class_name,
        (_Stage31Base,),
        {"__module__": __name__, "_spec": spec, "__doc__": f"Generator for {spec.stage}: {spec.title}."},
    )
    globals()[spec.class_name] = GeneratorRegistry.register(spec.registry)(cls)
    __all__.append(spec.class_name)


for _spec in _SPECS:
    _register(_spec)
