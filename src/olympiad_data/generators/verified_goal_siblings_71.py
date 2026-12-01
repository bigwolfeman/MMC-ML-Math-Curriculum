"""Band 71 sibling stages (Real Analysis I), per G9 ``verified-goal-71.md`` §8.

Seven siblings reuse the parent instance and replace only the question
(71.12-71.15, 71.17, 71.18, 71.20). Three need a new instance design, because
no corrected question of the old instance exists:

* 71.11 (beside 71.1, B-1): the old question defines no sequence and its bound
  terms contradict its monotone check. New instance: a_n=(un+v)/(n+w).
* 71.16 (beside 71.6, B-6): 71.6 draws 71.4's instance. New instance: the
  finite tail-window sup and inf the title names, a_n=(-1)^n(u+v/n).
* 71.19 (beside 71.9, B-5): the radius is printed in the series. New
  instance: (x-c)^(2n) over (R^2)^n, so R is a square root the ratio test
  produces. It draws the parent's (centre, R, variant) in the parent's rng
  order, so seed s is G9's corrected seed-s draw.

The question-only siblings print the exact sentences G9 designed and linted
(§5), so a G9 beside record of seed s is this generator's seed-s record.
"""
from __future__ import annotations

import math
import random
from fractions import Fraction
from typing import Optional, Sequence

from olympiad_data.generators.trace_notation import MINUS, num, signed
from olympiad_data.generators.verified_goal_siblings_base import (
    LABEL_SEP, Ask, find_check, grp, rat, sibling,
)
from olympiad_data.generators.verified_goal_steps import renders


def _q_text(value) -> str:
    """A question literal: ASCII minus, as the old surfaces print it."""
    v = Fraction(value)
    return str(v.numerator) if v.denominator == 1 else f"{v.numerator}/{v.denominator}"


def _m(text: str) -> str:
    """Trace notation: every ASCII minus in a given becomes U+2212."""
    return text.replace("-", MINUS)


def _after(label: str, old: str) -> str:
    """The value after ``label=`` in an old answer (``N=53`` -> ``53``)."""
    head, sep, tail = old.partition(label + "=")
    if not sep:
        raise ValueError(f"old answer {old!r} has no {label}= field")
    return tail.split(",", 1)[0]


# ---------------------------------------------------------------------------
# 71.12 beside 71.2: least N for |a_n - L| < 1/m  (B-2, B-8, B-10, B-16)
# ---------------------------------------------------------------------------


def _nonconstant(checks: Sequence[dict]) -> bool:
    c = find_check(checks, "limit_witness_linear_frac")
    # p*s == q*r is the constant sequence p/r (B-8): N=1 with no inequality.
    return c["p"] * c["s"] != c["q"] * c["r"]


@sibling("71.12", "71.2", "VAL", accept=_nonconstant,
         inputs={"limit_witness_linear_frac": ("p", "q", "r", "s", "eps_num", "eps_den")})
def _ask_71_12(checks, old: Optional[str]) -> Ask:
    c = find_check(checks, "limit_witness_linear_frac")
    p, q, r, s, m = c["p"], c["q"], c["r"], c["s"], c["eps_den"]
    if c["eps_num"] != 1:
        raise ValueError("71.12 expects eps=1/m")
    seq = f"a_n=({p}n{q:+})/({r}n{s:+})"
    return Ask(
        question=(f"Let {seq} for n≥1. Find the least N≥1 such that |a_n-L|<1/{m} "
                  f"for every n≥N, where L is the limit of a_n."),
        given=_m(f"{seq}, n≥1, ε=1/{m}"),
        goal="least N: |a_n−L|<ε ∀n≥N",
        answer=grp(int(_after("N", old))) if old is not None else grp(c["N"]),
    )


# ---------------------------------------------------------------------------
# 71.13 beside 71.3: least N for c/n < 1/m  (B-2)
# ---------------------------------------------------------------------------


@sibling("71.13", "71.3", "VAL", inputs={"squeeze_witness": ("lo_coef", "hi_coef", "eps")})
def _ask_71_13(checks, old: Optional[str]) -> Ask:
    c = find_check(checks, "squeeze_witness")
    coef = c["hi_coef"][0]
    m = c["eps"][1]
    if c["eps"][0] != 1 or c["hi_coef"][1] != 1:
        raise ValueError("71.13 expects integer c and eps=1/m")
    return Ask(
        question=(f"A sequence satisfies |a_n|≤{coef}/n for every n≥1. Find the least N≥1 "
                  f"such that {coef}/n<1/{m} for every n≥N."),
        given=f"|a_n|≤{coef}/n, n≥1, ε=1/{m}",
        goal="least N: c/n<ε ∀n≥N",
        answer=grp(int(_after("N", old))) if old is not None else grp(c["N"]),
    )


# ---------------------------------------------------------------------------
# 71.14 beside 71.4: converges? limit L or the gap  (B-13, B-7, B-16)
# ---------------------------------------------------------------------------


@sibling("71.14", "71.4", "VV", inputs={"subseq_limits_distinct": ("even_limit", "odd_limit")})
def _ask_71_14(checks, old: Optional[str]) -> Ask:
    c = find_check(checks, "subseq_limits_distinct")
    e = f"{c['even_limit'][0]}/{c['even_limit'][1]}"
    o = f"{c['odd_limit'][0]}/{c['odd_limit'][1]}"
    ev, ov = Fraction(*c["even_limit"]), Fraction(*c["odd_limit"])
    if old is not None:
        converges = old.startswith("converges")
    else:
        converges = ev == ov
    answer = (f"converges{LABEL_SEP}L={rat(ev)}" if converges
              else f"diverges{LABEL_SEP}gap={rat(ev - ov)}")
    return Ask(
        question=(f"A sequence a_n has a_(2k)→{e} and a_(2k+1)→{o} as k→∞. Decide whether a_n "
                  f"converges. If it converges, give its limit L; if not, give the gap, "
                  f"lim a_(2k)-lim a_(2k+1)."),
        given=_m(f"a_(2k)→{e}, a_(2k+1)→{o}"),
        goal="lim a_n ∃? ∧ (L ∨ gap)",
        answer=answer,
    )


# ---------------------------------------------------------------------------
# 71.15 beside 71.5: least N for c/(N+1) < 1/m  (B-2)
# ---------------------------------------------------------------------------


@sibling("71.15", "71.5", "VAL", inputs={"cauchy_tail_witness": ("tail_coef", "eps")})
def _ask_71_15(checks, old: Optional[str]) -> Ask:
    c = find_check(checks, "cauchy_tail_witness")
    coef = c["tail_coef"][0]
    m = c["eps"][1]
    if c["eps"][0] != 1 or c["tail_coef"][1] != 1:
        raise ValueError("71.15 expects integer c and eps=1/m")
    return Ask(
        question=(f"A sequence satisfies |a_m-a_n|≤{coef}/(K+1) for every K≥0 and all m,n≥K. "
                  f"Find the least N≥0 such that {coef}/(N+1)<1/{m}."),
        given=_m(f"|a_m-a_n|≤{coef}/(K+1) ∀m,n≥K, ε=1/{m}"),
        goal="least N: c/(N+1)<ε",
        answer=grp(int(_after("N", old))) if old is not None else grp(c["N"]),
    )


# ---------------------------------------------------------------------------
# 71.17 beside 71.7: series gate with the value asked  (B-3, B-11, B-15)
# ---------------------------------------------------------------------------


def _series_value(c: dict, converges: bool) -> str:
    if c["kind"] == "geometric":
        r = Fraction(*c["params"]["r"])
        if converges:
            return f"S={rat(1 / (1 - r))}"
        return f"|r|{MINUS}1={rat(abs(r) - 1)}"
    p = Fraction(*c["params"]["p"])
    return f"p{MINUS}1={rat(p - 1)}"


def _series_lane(checks) -> str:
    """71.17's two families state different theorems (HasSum of a geometric
    series, Summable of a p-series), so each is its own tool-record lane."""
    kind = find_check(checks, "series_gate")["kind"]
    return {"geometric": "geometric", "p_series": "pseries"}[kind]


@sibling("71.17", "71.7", "VV", inputs={"series_gate": ("kind", "params")},
         lanes=("geometric", "pseries"), lane_of=_series_lane)
def _ask_71_17(checks, old: Optional[str]) -> Ask:
    c = find_check(checks, "series_gate")
    if old is not None:
        converges = old.startswith("converges")
    else:
        converges = bool(c["converges"])
    verdict = "converges" if converges else "diverges"
    if c["kind"] == "geometric":
        rn, rd = c["params"]["r"]
        ratio = f"{rn}" if rd == 1 else f"{rn}/{rd}"
        series = f"Σ_(n≥0)({ratio})^n"
        question = (f"Decide whether the series {series} converges. If it converges, give its sum S; "
                    f"if not, give |r|-1, where r is its ratio.")
        goal = "Σ convergent? ∧ (S ∨ |r|−1)"
    elif c["kind"] == "p_series":
        pn, pd = c["params"]["p"]
        exponent = f"{pn}" if pd == 1 else f"({pn}/{pd})"
        series = f"Σ_(n≥1)1/n^{exponent}"
        question = f"Decide whether the series {series} converges, and give p-1, where p is its exponent."
        goal = "Σ convergent? ∧ p−1"
    else:
        raise ValueError(f"71.17: unsupported series kind {c['kind']!r}")
    return Ask(question=question, given=_m(series), goal=goal,
               answer=f"{verdict}{LABEL_SEP}{_series_value(c, converges)}")


# ---------------------------------------------------------------------------
# 71.18 beside 71.8: alternating series bound, series defined  (B-4)
# ---------------------------------------------------------------------------


@sibling("71.18", "71.8", "VAL", inputs={"alt_series_bound": ("kind", "a", "b", "N")})
def _ask_71_18(checks, old: Optional[str]) -> Ask:
    c = find_check(checks, "alt_series_bound")
    if c["kind"] != "reciprocal":
        raise ValueError("71.18 expects the reciprocal kind")
    a, b, N = c["a"], c["b"], c["N"]
    value = _after("error<", old).lstrip("=") if old is not None else f"{c['bound'][0]}/{c['bound'][1]}"
    return Ask(
        question=(f"Let c_n=1/(an+b) with a={a}, b={b}, and let S=Σ_(n≥1)(-1)^(n+1)c_n. "
                  f"The alternating series estimate bounds |S-S_{N}|, where S_{N} is the sum of the "
                  f"first {N} terms, by the first omitted term. Give that bound."),
        given=_m(f"c_n=1/({a}n+{b}), S=Σ_(n≥1)(-1)^(n+1)c_n, N={N}"),
        goal="c_(N+1) ≥ |S−S_N|",
        answer=rat(Fraction(value)),
    )


# ---------------------------------------------------------------------------
# 71.20 beside 71.10: S_N of the telescoping series  (B-14)
# ---------------------------------------------------------------------------


@sibling("71.20", "71.10", "VAL", inputs={"telescope_partial_sum": ("N",)})
def _ask_71_20(checks, old: Optional[str]) -> Ask:
    c = find_check(checks, "telescope_partial_sum")
    N = c["N"]
    value = (Fraction(_after(f"S_{N}", old)) if old is not None
             else Fraction(c["sum_num"], c["sum_den"]))
    return Ask(
        question=f"Let S_N=Σ_(n=1)^N 1/(n(n+1)). Find S_{N}.",
        given=f"S_N=Σ_(n=1)^N 1/(n(n+1)), N={N}",
        goal="S_N",
        answer=rat(value),
    )


# ---------------------------------------------------------------------------
# 71.11 beside 71.1 (NEW, B-1): a_n=(un+v)/(rn+w), verdict plus inf and sup
# ---------------------------------------------------------------------------
#
# a_n - u/r = k/(r(rn+w)) with k = rv - uw. For n >= 1, r >= 1 and w >= 0 the
# denominator is positive and increasing, so k < 0 makes a_n strictly
# increasing (inf = a_1, attained; sup = u/r, the limit, not attained) and
# k > 0 strictly decreasing (sup = a_1, inf = u/r). k = 0 is the constant
# sequence and is never drawn. r ranges over 2..5 so the limit is a quotient
# the trace computes, not the printed leading coefficient.


def _mobius_values(u: int, v: int, r: int, w: int) -> tuple[int, Fraction, Fraction, Fraction]:
    k = r * v - u * w
    a1 = Fraction(u + v, r + w)
    limit = Fraction(u, r)
    inf, sup = (a1, limit) if k < 0 else (limit, a1)
    return k, a1, inf, sup


def _build_71_11(rng: random.Random) -> tuple[list[dict], str]:
    # One printed shape, (un±v)/(rn+w), so the question and the Lean
    # statement have one template: |u| >= 2, v != 0, w >= 1. r >= 2: with
    # r = 1 the limit is the printed leading coefficient, a copy (measured:
    # 92/400 draws put an answer field in the question).
    while True:
        u = rng.choice([x for x in range(-9, 10) if abs(x) >= 2])
        r = rng.randint(2, 5)
        w = rng.randint(1, 9)
        v = rng.choice([x for x in range(-20, 21) if x != 0])
        if r * v - u * w != 0:
            break
    k, a1, inf, sup = _mobius_values(u, v, r, w)
    direction = "increasing" if k < 0 else "decreasing"
    check = {"op": "mobius_monotone_bounds", "u": u, "v": v, "r": r, "w": w, "direction": direction,
             "k": k, "a1": [a1.numerator, a1.denominator],
             "inf": [inf.numerator, inf.denominator], "sup": [sup.numerator, sup.denominator]}
    return [check], f"{direction},inf={inf},sup={sup}"


def _lin(coef: int, const: int) -> str:
    """``coef*n + const`` as the question prints it (ASCII minus, 1n written n)."""
    lead = {1: "n", -1: "-n", 0: ""}.get(coef, f"{coef}n")
    if not lead:
        return str(const)
    return lead if const == 0 else f"{lead}{const:+}"


def _seq_71_11(u: int, v: int, r: int, w: int) -> str:
    return f"a_n=({_lin(u, v)})/({_lin(r, w)})"


@renders("mobius_monotone_bounds", goal="a_n↑∨↓, inf a_n, sup a_n")
def _render_mobius_monotone_bounds(c: dict) -> tuple[str, ...]:
    u, v, r, w, k = c["u"], c["v"], c["r"], c["w"], c["k"]
    a1 = Fraction(*c["a1"])
    limit = Fraction(u, r)
    bottom = _m(_lin(r, w))
    arrow = "↑" if k < 0 else "↓"
    rel = "<" if k < 0 else ">"
    lines = [
        f"eval: lim_(n→∞)a_n={_eq_chain(f'{num(u)}/{num(r)}', _frac(limit))}",
        f"rw: a_n{MINUS}{paren_frac(limit)}=({num(r)}·{paren_int(v)}{MINUS}{paren_int(u)}·{num(w)})/({num(r)}({bottom}))",
        f"eval: {num(r)}·{paren_int(v)}{MINUS}{paren_int(u)}·{num(w)}={num(k)}",
        f"gate: {num(k)}{rel}0, {bottom}↑ ⇒ a_n{arrow}",
        f"eval: a_1=({num(u)}+{paren_int(v)})/({num(r)}+{num(w)})={_frac(a1)}",
    ]
    if k < 0:
        lines.append(f"fact: inf a_n=a_1={_frac(a1)}, sup a_n={_frac(limit)}")
    else:
        lines.append(f"fact: sup a_n=a_1={_frac(a1)}, inf a_n={_frac(limit)}")
    return tuple(lines)


def _eq_chain(expr: str, value: str) -> str:
    """``expr=value``, or ``value`` alone when the expression already reads as it."""
    return value if expr == value else f"{expr}={value}"


def paren_int(value: int) -> str:
    return f"({num(value)})" if value < 0 else num(value)


def paren_frac(value: Fraction) -> str:
    text = _frac(value)
    return f"({text})" if value < 0 else text


def _frac(value: Fraction) -> str:
    if value.denominator == 1:
        return num(value.numerator)
    return f"{num(value.numerator)}/{num(value.denominator)}"


@sibling("71.11", "71.1", "VV", build=_build_71_11,
         inputs={"mobius_monotone_bounds": ("u", "v", "r", "w")})
def _ask_71_11(checks, old: Optional[str]) -> Ask:
    c = find_check(checks, "mobius_monotone_bounds")
    u, v, r, w = c["u"], c["v"], c["r"], c["w"]
    k, _a1, inf, sup = _mobius_values(u, v, r, w)
    if k == 0:
        raise ValueError("71.11: constant sequence")
    direction = "increasing" if k < 0 else "decreasing"
    seq = _seq_71_11(u, v, r, w)
    return Ask(
        question=(f"Let {seq} for n≥1. Decide whether a_n is increasing or decreasing, "
                  f"and give inf a_n and sup a_n over n≥1."),
        given=_m(f"{seq}, n≥1"),
        goal="a_n↑∨↓, inf a_n, sup a_n",
        answer=f"{direction}{LABEL_SEP}inf={rat(inf)}{LABEL_SEP}sup={rat(sup)}",
    )


# ---------------------------------------------------------------------------
# 71.16 beside 71.6 (NEW, B-6): tail-window sup and inf of (-1)^n (u + v/n)
# ---------------------------------------------------------------------------
#
# Even terms u + v/n decrease to u; odd terms -(u + v/n) increase to -u
# (v > 0, u >= 1). Over the window n >= N the sup is the first even index
# e >= N and the inf is the first odd index o >= N; neither depends on terms
# past them, which is what makes the window finite.


def _build_71_16(rng: random.Random) -> tuple[list[dict], str]:
    # u >= 1: one printed shape (-1)^n(u+v/n) for the question and the Lean
    # statement; u = 0 would print (-1)^n(v/n), a second template.
    u = rng.randint(1, 9)
    v = rng.randint(1, 20)
    N = rng.randint(1, 30)
    e = N if N % 2 == 0 else N + 1
    o = N if N % 2 == 1 else N + 1
    sup = Fraction(u) + Fraction(v, e)
    inf = -(Fraction(u) + Fraction(v, o))
    check = {"op": "alternating_tail_window", "u": u, "v": v, "N": N, "even_index": e, "odd_index": o,
             "sup": [sup.numerator, sup.denominator], "inf": [inf.numerator, inf.denominator]}
    return [check], f"({sup}, {inf})"


@renders("alternating_tail_window", goal="sup_(n≥N)a_n, inf_(n≥N)a_n")
def _render_alternating_tail_window(c: dict) -> tuple[str, ...]:
    u, v, N, e, o = c["u"], c["v"], c["N"], c["even_index"], c["odd_index"]
    sup, inf = Fraction(*c["sup"]), Fraction(*c["inf"])
    lead = "" if u == 0 else f"{num(u)}+"

    def term(n: str) -> str:
        return f"{lead}{num(v)}/{n}"

    return (
        f"rw: a_(2j)={term('(2j)')}↓, a_(2j+1)={MINUS}({term('(2j+1)')})↑",
        f"eval: min{{2j≥{num(N)}}}={num(e)}, min{{2j+1≥{num(N)}}}={num(o)}",
        f"eval: sup=a_{num(e)}={_eq_chain(term(num(e)), _frac(sup))}",
        f"eval: inf=a_{num(o)}={_eq_chain(f'{MINUS}({term(num(o))})', _frac(inf))}",
    )


@sibling("71.16", "71.6", "VAL", build=_build_71_16,
         inputs={"alternating_tail_window": ("u", "v", "N")})
def _ask_71_16(checks, old: Optional[str]) -> Ask:
    c = find_check(checks, "alternating_tail_window")
    u, v, N = c["u"], c["v"], c["N"]
    e = N if N % 2 == 0 else N + 1
    o = N if N % 2 == 1 else N + 1
    sup = Fraction(u) + Fraction(v, e)
    inf = -(Fraction(u) + Fraction(v, o))
    inner = f"{v}/n" if u == 0 else f"{u}+{v}/n"
    return Ask(
        question=(f"Let a_n=(-1)^n({inner}) for n≥1. Find sup a_n and inf a_n over n≥{N}. "
                  f"Give them as (sup, inf)."),
        given=_m(f"a_n=(-1)^n({inner}), n≥{N}"),
        goal="(sup_(n≥N)a_n, inf_(n≥N)a_n)",
        answer=f"({rat(sup)}, {rat(inf)})",
    )


# ---------------------------------------------------------------------------
# 71.19 beside 71.9 (NEW, B-5): radius of sum (x-c)^(2n)/w_n with w_n over R^2
# ---------------------------------------------------------------------------


def _build_71_19(rng: random.Random) -> tuple[list[dict], str]:
    # The parent's draw order (verified_goal_breadth 71.9): centre, R, variant.
    center = rng.randint(-9, 9)
    R = rng.randint(2, 12)
    variant = rng.choice(["geometric", "over_n", "over_n2"])
    check = {"op": "radius_even_power", "center": center, "d": R * R, "variant": variant, "R": R}
    return [check], f"R={R}"


def _shift(center: int) -> str:
    return "x" if center == 0 else f"x{-center:+d}"


@renders("radius_even_power", goal="R")
def _render_radius_even_power(c: dict) -> tuple[str, ...]:
    center, d, variant, R = c["center"], c["d"], c["variant"], c["R"]
    x = _m(_shift(center))
    q = f"({x})²/{num(d)}"
    if variant == "geometric":
        ratio = f"eval: |a_(n+1)/a_n|={q}"
    elif variant == "over_n":
        ratio = f"eval: |a_(n+1)/a_n|={q}·n/(n+1)→{q}"
    else:
        ratio = f"eval: |a_(n+1)/a_n|={q}·n²/(n+1)²→{q}"
    return (
        ratio,
        f"gate: {q}<1",
        f"rw: ({x})²<{num(d)}",
        f"eval: {num(d)}={num(R)}²",
        f"rw: |{x}|<{num(R)}",
    )


@sibling("71.19", "71.9", "VAL", build=_build_71_19,
         inputs={"radius_even_power": ("center", "d", "variant")})
def _ask_71_19(checks, old: Optional[str]) -> Ask:
    c = find_check(checks, "radius_even_power")
    center, d, variant = c["center"], c["d"], c["variant"]
    R = math.isqrt(d)
    if R * R != d:
        raise ValueError("71.19: d is not a square")
    denominator = {"geometric": f"{d}^n", "over_n": f"n*{d}^n", "over_n2": f"n^2*{d}^n"}[variant]
    first = 0 if variant == "geometric" else 1
    shift = "x" if center == 0 else f"x{-center:+d}"
    series = f"Σ_(n≥{first})({shift})^(2n)/({denominator})"
    return Ask(
        question=f"Find the radius of convergence R of the power series {series}.",
        given=_m(series),
        goal="R",
        answer=grp(R),
    )
