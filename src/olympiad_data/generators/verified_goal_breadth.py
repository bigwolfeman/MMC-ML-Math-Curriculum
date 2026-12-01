"""Stages 71-84 breadth verified-generator layer.

Mirrors the 58-62 ``verified_goal`` module: each substage emits the standard
colon envelope carrying one ``check: verified_goal data=b64:<payload>`` leaf that
the ``certification.oracles.verified_goal`` oracle RECOMPUTES exactly (real C2,
not self-attestation). Assembly substages (title contains "Assembly") append the
62-style proof-graph block and escalate to C3.

Every payload here is TRUE by construction: parameters are drawn by a seeded rng
and the certified quantities (witness N, closed-form sum, bound, endpoint
verdict) are computed from them, never asserted. The per-root data builders live
in ``_DATA_BUILDERS``; registration auto-covers whatever roots have a builder, so
new stage clusters are added by dropping in a builder (no churn on shipped ones).
"""

from __future__ import annotations

import math
from dataclasses import dataclass
from fractions import Fraction
from typing import Callable, Optional
import random

from olympiad_data.core.types import Domain
from olympiad_data.curriculum.stages import SUBSTAGE_CONFIGS
from olympiad_data.curriculum.breadth_siblings import SIBLING_STAGE_IDS
from olympiad_data.generators.base import Problem, ProblemGenerator, ReasoningStep
from olympiad_data.generators.registry import GeneratorRegistry
from olympiad_data.generators.verified_goal import _payload, _question, _step
from olympiad_data.generators.verified_goal_steps import render_checks, render_goal, render_route


def _line_kind(line: str) -> str:
    """Step kind is the DSL prefix of the rendered line (``eval:`` -> ``eval``)."""
    head, _, _ = line.partition(":")
    return head.strip() or "eval"

__all__: list[str] = []

_CASE_TYPES = ("standard", "zero", "one", "boundary", "wide", "reject")

# Per-root leaf check ids -- MUST match certification.oracles.verified_goal._CHECK_IDS.
_CHECK_IDS = {
    71: "verified_analysis_sequences_exact",
    72: "verified_analysis_functions_exact",
}


def _case(selected: str) -> str:
    return selected if selected in _CASE_TYPES else "standard"


def _root(stage: str) -> int:
    return int(stage.split(".", 1)[0])


def _registry_name(stage: str) -> str:
    return "verified_goal_" + stage.replace(".", "_")


def _safe_class_name(stage: str) -> str:
    return "VerifiedGoal" + "".join(part.zfill(2) for part in stage.split(".")) + "Generator"


def _domain(config) -> Domain:
    return sorted(config.allowed_domains, key=lambda item: item.value)[0]


def _problem_type(stage: str, title: str) -> str:
    """Registered problem type. Never ``_proof_assembly`` -- see below.

    RETIRED 2026-07-25: this used to append ``_proof_assembly`` whenever the
    substage TITLE contained the word "Assembly". That string triggers the
    ``problem_type_min_levels`` blanket in ``certification/policy.py``, which
    requires C3_PROOF_ASSEMBLY. But the breadth builders emit exactly ONE leaf
    and go through the legacy single-payload oracle path (``_RECOMPUTE_ROOTS``
    is 58-62 only), so C3 is structurally unreachable: every one of the 14
    "Assembly" substages (71.10, 72.10, 73.8, 74.10, 75.8, 76.8, 77.8, 78.9,
    79.8, 80.8, 81.8, 82.8, 83.8, 84.9) required C3, achieved C2, and FAILED
    certification on 100% of samples.

    That is not a cosmetic failure. With ``require_certification`` the shard
    builder quarantines, retries to ``max_attempts``, and then RAISES
    (``shard_manager``), so these stages would hard-crash shard generation the
    moment bands 71-84 are scheduled. They are latent only because the composed
    run currently stops at 70.6.

    Classifying them by title was the bug: a stage is an assembly because of
    what it PROVES, not what it is called. Per the standing honest-C3 ruling
    (maintainer 2026-07-20, and the 24.14/28.9 precedent in policy.py), a single-leaf
    assembly is honest C2 and must not be faked back up to C3.

    Re-enabling a genuine C3 tier here needs BOTH: a builder that emits >=2
    independently-recomputable leaves in a real DAG (leaf k+1 consuming leaf k),
    and this root added to ``_RECOMPUTE_ROOTS`` so the oracle recomputes the
    leaves instead of echoing one payload. That is a redesign, tracked as such
    -- do not restore the title check to make the ceremony reappear.
    """
    return _registry_name(stage)


# ---------------------------------------------------------------------------
# Stage 71 -- Real Analysis I: sequences and series
# ---------------------------------------------------------------------------


# Reciprocal-epsilon denominators for the witness stages (71.3, 71.5). Written
# out rather than `randint(10, 500)` because an epsilon is a chosen tolerance,
# and every entry here is one a person would actually pick; the point of the
# list is that there are 21 of them, not that they are round.
#
# D-12 (2026-08-01): these two stages replayed 8 and 9 instances respectively
# for the whole of training -- coef in {2,3,4,5} x eps_den in {50,100}, and
# {1,2,3} x {50,100,200}. `scripts/audit_canned_instances.py` ranked 71.3 fifth
# thinnest in the corpus. The mathematics bounds nothing here: |a_n| <= c/n with
# eps = 1/m admits every positive integer pair (c, m), and the derivation is
# byte-for-byte the same shape at every one of them.
_EPS_DENS = (10, 15, 20, 25, 30, 40, 50, 60, 75, 80, 100,
             120, 125, 150, 160, 200, 240, 250, 300, 400, 500)

# Coefficient range shared by the two witness stages. 30 x 21 = 630 instances,
# which clears the detector's ~200-instance saturation ceiling with margin
# rather than landing on it.
_WITNESS_COEF_MAX = 30


def _coprime_pairs(num_max: int, den_max: int) -> tuple[tuple[int, int], ...]:
    """Reduced fractions n/d with 1<=n<=num_max, 1<=d<=den_max.

    Reduced-only so that 2/4 and 1/2 are not two "different" instances carrying
    the same mathematics -- a wider pool of the same problem is exactly the fake
    variety this repair exists to avoid.
    """

    return tuple(
        (n, d)
        for n in range(1, num_max + 1)
        for d in range(1, den_max + 1)
        if math.gcd(n, d) == 1
    )


# 71.7 geometric ratios: every reduced |r| = n/d up to 15/15 except 1/1, taken
# with both signs. (1,1) is dropped only because `(1/1)^n` reads as noise; r=-1
# and every |r|>1 stay, so the diverging boundary is still covered.
_GEOMETRIC_RATIOS = tuple(
    (sign * n, d)
    for (n, d) in _coprime_pairs(20, 20)
    if (n, d) != (1, 1)
    for sign in (1, -1)
)
# 71.7 p-series exponents: reduced p = n/d up to 20/10, so p straddles 1 from
# both sides at many distances rather than at the five hand-picked values that
# made this stage an 11-instance lookup table.
_P_SERIES_EXPONENTS = _coprime_pairs(20, 10)

# 71.4/71.6 subsequential limits: reduced rationals in (-5, 5) with denominator
# at most 3. Integers alone gave 7 values and a 49-instance pool; the fractions
# also stop the answer's `gap=` witness from always being an integer the model
# can read off a subtraction it has already seen a hundred times.
_SUBSEQ_LIMITS = tuple(
    Fraction(p, q)
    for q in (1, 2, 3)
    for p in range(-5 * q + 1, 5 * q)
    if math.gcd(abs(p), q) == 1
)


def _limit_witness_N(p: int, q: int, r: int, s: int, eps_den: int) -> int:
    """Smallest N>=1 with |a_N - L| = |qr-ps|/(r(rN+s)) < 1/eps_den (r>0, rN+s>0)."""

    num = abs(q * r - p * s)
    eps = Fraction(1, eps_den)
    if num == 0:
        return 1  # a_n == L identically; any N works
    n = max(1, math.ceil((Fraction(num * eps_den, r) - s) / r))
    while Fraction(num, r * (r * n + s)) >= eps:
        n += 1
    return n


def _analysis71_data(stage: str, title: str, case_name: str, rng: random.Random):
    family = "verified_analysis_" + stage.replace(".", "_")
    leaf = "L_ana"

    if stage == "71.1":  # Monotonicity and Boundedness (monotone_diff + bound_pair)
        direction = rng.choice(("increasing", "decreasing"))
        magnitude = rng.randint(1, 4)
        a = magnitude if direction == "increasing" else -magnitude
        shifts = [rng.randint(0, 3), rng.randint(0, 3)]
        base = rng.randint(1, 3)
        lo, hi = [base, 1], [base + 2, 1]
        terms = [[2 * base + 1, 2], [3 * base + 1, 3]]  # base+1/2, base+1/3 in [base, base+2)
        checks = [
            {"op": "monotone_diff_frac", "num_poly": [a], "den_roots_shift": shifts, "direction": direction},
            {"op": "bound_pair", "lo": lo, "hi": hi, "terms": terms, "strict_hi": True},
        ]
        answer = f"{direction}_bounded"
        # "terms bounded in" asserted half the answer (`{direction}_bounded`);
        # the interval is the given, the boundedness is what bound_pair proves.
        surface = f"diff_num=[{a}], shifts={shifts}, terms in [{base},{base+2})"

    elif stage == "71.2":  # Explicit N Witnesses (limit_witness_linear_frac)
        p = rng.choice([3, 5, 7])
        r = rng.choice([2, 3, 4])
        q = rng.choice([-2, 1, 2])
        s = rng.choice([1, 3, 5])
        eps_den = rng.choice([50, 100, 200])
        N = _limit_witness_N(p, q, r, s, eps_den)
        checks = [{"op": "limit_witness_linear_frac", "p": p, "q": q, "r": r, "s": s,
                   "L_num": p, "L_den": r, "eps_num": 1, "eps_den": eps_den, "N": N}]
        answer = f"N={N}"
        # L dropped: it is the limit the trace computes from the leading
        # coefficients before it can size N, and it is determined by p and r.
        surface = f"a_n=({p}n{q:+})/({r}n{s:+}), eps=1/{eps_den}"

    elif stage == "71.3":  # Squeeze Witness Atoms (squeeze_witness)
        # Least N with c/N < 1/m is c*m+1 (strict inequality on the integers),
        # which is what the renderer's `N=c*m+1` branch and the `_b_71_3` binder
        # both reconstruct. Every (c, m) in the grid is a valid instance.
        coef = rng.randint(1, _WITNESS_COEF_MAX)
        eps_den = rng.choice(_EPS_DENS)
        N = coef * eps_den + 1
        checks = [{"op": "squeeze_witness", "lo_coef": [-coef, 1], "hi_coef": [coef, 1],
                   "eps": [1, eps_den], "N": N}]
        answer = f"N={N}"
        surface = f"|a_n|<={coef}/n, eps=1/{eps_den}"

    elif stage in {"71.4", "71.6"}:  # Subsequences / Limsup-Liminf (subseq_limits_distinct)
        # D-12 (2026-08-01): the limits were integers in [-3,3], so the stage
        # replayed 49 instances -- 7 shared-limit ones and 42 gaps, every gap an
        # integer in [-6,6]. The rationals below take the pool past 1,500 and
        # make the `gap=` witness a subtraction the model has to perform rather
        # than a difference of two small integers it has already memorised.
        el = rng.choice(_SUBSEQ_LIMITS)
        # Balance the converge/diverge split: independent draws made el==ol only
        # ~1/39 of the time. Force equal ~50% of the time.
        if rng.random() < 0.5:
            ol = el
        else:
            ol = rng.choice([x for x in _SUBSEQ_LIMITS if x != el])
        distinct = el != ol
        # The two limits are printed in a NON-CANONICAL representation (each
        # scaled by an independent 1..3), and this is load-bearing rather than
        # decorative. With canonical forms the question read `even_limit=-1,
        # odd_limit=-1` and the verdict was decidable by noticing that the two
        # strings are the same character sequence -- a shortcut with no
        # mathematics in it at all, and one the widening above would otherwise
        # have left untouched. Written as `-3/3` against `-4/4` the model has to
        # reduce both before it can compare them. The oracle and the answer
        # binder both read these through `Fraction`, which reduces, so nothing
        # downstream sees the scale.
        #
        # It also removes a claim-echo the detector could not previously see:
        # on the agreeing branch the answer IS the shared limit (the theorem is
        # an equality), so a canonical surface hands `L` over verbatim. That was
        # already true for the integer limits -- 139 of 2,000 draws hid it only
        # because a single-character value is below
        # `test_question_does_not_state_the_answer`'s 2-character floor.
        el_scale, ol_scale = rng.randint(1, 3), rng.randint(1, 3)
        el_shown = [el.numerator * el_scale, el.denominator * el_scale]
        ol_shown = [ol.numerator * ol_scale, ol.denominator * ol_scale]
        checks = [{"op": "subseq_limits_distinct",
                   "even_limit": el_shown, "odd_limit": ol_shown,
                   "distinct": distinct}]
        # The question used to state `distinct={distinct}` and the answer was
        # `diverges`/`converges` -- a rename of a field it was handed. Measured
        # over 400 draws, reading that one field scored 100%, which is strictly
        # worse than the 50% a coin flip gets: there was nothing to learn and a
        # perfect score was available. `distinct` stays in `checks` (the oracle
        # cross-checks it against the two limits) but leaves the surface, so the
        # comparison has to be made rather than read.
        #
        # The verdict alone would still be one bit, so it carries the quantity
        # that decides it -- the shared limit when the subsequences agree, the
        # signed separation when they do not. Both are already derived on the
        # trace (`eval: a_(2k)→−2, a_(2k+1)→−3` then `eval: (−2)−(−3)=1`), so
        # this needs no new renderer, and the answer stops being a copy.
        answer = f"diverges,gap={el - ol}" if distinct else f"converges,L={el}"
        surface = (f"even_limit={el_shown[0]}/{el_shown[1]}, "
                   f"odd_limit={ol_shown[0]}/{ol_shown[1]}")

    elif stage == "71.5":  # Cauchy Witness Atoms (cauchy_tail_witness)
        # Least N with c/(N+1) < 1/m is c*m: at N=c*m the tail is c/(c*m+1)
        # < 1/m, and at N=c*m-1 it is exactly 1/m, which fails the strict gate.
        coef = rng.randint(1, _WITNESS_COEF_MAX)
        eps_den = rng.choice(_EPS_DENS)
        N = coef * eps_den  # coef/(N+1) < 1/eps_den
        checks = [{"op": "cauchy_tail_witness", "tail_coef": [coef, 1], "eps": [1, eps_den], "N": N}]
        answer = f"N={N}"
        surface = f"tail {coef}/(N+1), eps=1/{eps_den}"

    elif stage == "71.7":  # Series Gates (series_gate)
        # `p-series p=3/2` handed over the deciding number with a label on it,
        # so comparing that one field to 1 scored 100% over 400 draws on both
        # lanes. The series is now written out and the exponent (or ratio) has
        # to be read off the notation instead -- which is the actual skill this
        # stage is named for. The witness is the margin that decides the gate,
        # or the sum itself when the geometric series has one; every witness is
        # already computed on an existing trace line, so no renderer changes.
        # D-12 (2026-08-01): six hand-picked ratios and five hand-picked
        # exponents made this an 11-instance lookup table. Both lanes now draw
        # from the full reduced-fraction grid, and the geometric lane draws
        # BOTH SIGNS -- |r| was never exercised at all when every ratio was
        # positive, which is half of the gate the stage is named for.
        if rng.random() < 0.5:
            rn, rd = rng.choice(_GEOMETRIC_RATIOS)
            r = Fraction(rn, rd)
            converges = abs(r) < 1
            checks = [{"op": "series_gate", "kind": "geometric", "params": {"r": [rn, rd]},
                       "converges": converges}]
            ratio_text = f"{rn}" if rd == 1 else f"{rn}/{rd}"
            surface = f"Σ_(n≥0)({ratio_text})^n"
            # `eval: Σ_(n≥0)r^n=1/(1−2/3)=1/1/3=3` already derives the sum.
            witness = f"S={Fraction(1, 1) / (1 - r)}" if converges else f"r−1={r - 1}"
        else:
            pn, pd = rng.choice(_P_SERIES_EXPONENTS)
            p = Fraction(pn, pd)
            converges = p > 1
            checks = [{"op": "series_gate", "kind": "p_series", "params": {"p": [pn, pd]},
                       "converges": converges}]
            exponent = f"{pn}" if pd == 1 else f"({pn}/{pd})"
            surface = f"Σ_(n≥1)1/n^{exponent}"
            witness = f"p−1={p - 1}"  # `eval: 3/2−1=1/2` on the trace
        answer = ("converges," if checks[0]["converges"] else "diverges,") + witness

    elif stage == "71.8":  # Alternating Error Bound (alt_series_bound, reciprocal)
        # c_n = 1/(a*n+b) decreases to zero for every a>0, b>=0, so the whole
        # grid is admissible; the truncation index N is likewise free. 12x12x14
        # = 2,016 instances against the 36 this replayed.
        a = rng.randint(1, 12)
        b = rng.randint(0, 11)
        N = rng.randint(2, 15)
        den = a * (N + 1) + b
        checks = [{"op": "alt_series_bound", "kind": "reciprocal", "a": a, "b": b, "N": N,
                   "bound": [1, den]}]
        answer = f"error<=1/{den}"
        # `bound=1/{den}` WAS the answer. den=a(N+1)+b is the first term the
        # alternating-series estimate drops, which the trace evaluates.
        surface = f"reciprocal a={a}, b={b}, N={N}"

    elif stage == "71.9":  # Power Series Radius (radius_geometric)
        # The ratio test gives R = d for every positive d and every centre, and
        # the endpoint classification depends only on the variant, so the whole
        # 19x11x3 grid is admissible. Was 5x3x3 = 45.
        center = rng.randint(-9, 9)
        rden = rng.randint(2, 12)
        variant = rng.choice(["geometric", "over_n", "over_n2"])
        rules = {"geometric": (False, False), "over_n": (False, True), "over_n2": (True, True)}
        cp, cm = rules[variant]
        endpoints = [
            {"x": [center + rden, 1], "converges": cp},
            {"x": [center - rden, 1], "converges": cm},
        ]
        checks = [{"op": "radius_geometric", "center": [center, 1], "ratio_den": [rden, 1],
                   "R": [rden, 1], "variant": variant, "endpoints": endpoints}]
        answer = f"R={rden}"
        # `ratio_den={rden}` and the answer `R={rden}` are the same number
        # under two names, so the stage scored by copying one labelled field.
        # Write the series out and make the radius be read off the notation --
        # the same repair 71.7 got when `p-series p=3/2` handed over the
        # deciding exponent with a label on it.
        shift = "" if center == 0 else f"{-center:+d}"
        denominator = {"geometric": f"{rden}^n",
                       "over_n": f"n*{rden}^n",
                       "over_n2": f"n^2*{rden}^n"}[variant]
        first = 0 if variant == "geometric" else 1
        surface = f"Σ_(n≥{first})(x{shift})^n/({denominator})"

    else:  # 71.10 Sequence/Series Assembly (telescope_partial_sum) -- C3
        # The series is fixed, so N is the ONLY instance knob this stage has --
        # which is why it was the thinnest pool in the corpus at five draws.
        # The telescoping identity S_N = N/(N+1) holds for every N and the
        # derivation is the same four lines at all of them, so the honest fix is
        # the full range the oracle admits (it caps N at 2,000) rather than five
        # round numbers. Kept under 1,000 so no rendered integer exceeds four
        # digits.
        N = rng.randint(2, 999)
        total = sum((Fraction(1, n * (n + 1)) for n in range(1, N + 1)), Fraction(0))
        tail = Fraction(1) - total  # = 1/(N+1)
        checks = [{"op": "telescope_partial_sum", "N": N,
                   "sum_num": total.numerator, "sum_den": total.denominator,
                   "limit_num": 1, "limit_den": 1,
                   "tail_bound_num": tail.numerator, "tail_bound_den": tail.denominator,
                   "eps_num": 1, "eps_den": N}]  # 1/(N+1) < 1/N
        answer = f"S_{N}={total.numerator}/{total.denominator}"
        # `S={total}` was the answer and `tail=1/{N+1}` the other certified
        # value; both fall out of the telescoping the trace performs.
        surface = f"sum 1/(n(n+1)), N={N}"

    data = {
        "family": family, "case": case_name, "substage": stage, "answer": answer,
        "certifies_leaf": leaf, "check_id": _CHECK_IDS[71], "surface": surface, "checks": checks,
    }
    return family, answer, data


_DATA_BUILDERS: dict[int, Callable] = {}  # populated by register_root() below / cluster modules


# ---------------------------------------------------------------------------
# Generator base + registration (mirrors verified_goal.py)
# ---------------------------------------------------------------------------


@dataclass(frozen=True, slots=True)
class _Spec:
    stage: str
    registry: str
    class_name: str
    title: str
    domain: Domain
    problem_type: str


class _VerifiedGoalBreadthBase(ProblemGenerator):
    _spec: _Spec

    @property
    def stage(self) -> str:
        return self._spec.stage

    @property
    def domain(self) -> Domain:
        return self._spec.domain

    @property
    def problem_types(self) -> list[str]:
        return [self._spec.problem_type, *_CASE_TYPES]

    def generate_reasoning(self, problem_data):
        """Derivation lines for a prebuilt ``data`` record.

        The builders already compute the full mathematics into ``checks``; this
        renders it back into visible steps. Returns ``()`` only when no check in
        the record has a registered renderer -- a gap tracked by
        ``tests/generators/test_verified_goal_steps_coverage.py``, not a design.
        """
        if not isinstance(problem_data, dict):
            return ()
        return render_checks(problem_data.get("checks"))

    def generate(self, problem_type: Optional[str] = None, difficulty: float = 1.0,
                 *, max_digits=None, min_digits=None, **kwargs) -> Problem:
        rng = kwargs.get("_rng", random)
        selected = problem_type or self._spec.problem_type
        if selected not in self.problem_types:
            raise ValueError(f"unsupported problem_type {selected!r}; expected one of {self.problem_types!r}")

        builder = _DATA_BUILDERS[_root(self._spec.stage)]
        _family, answer, data = builder(self._spec.stage, self._spec.title, _case(selected), rng)
        encoded = _payload(data)
        # `surface` lands in BOTH the question and this `given:` line, so every
        # character of it is paid for twice against the 512 ceiling. That
        # doubling is what drove 78.2's surface down to category counts until
        # the instance itself no longer fit in the question (D-11).
        #
        # A builder may set `restate_surface: False` to skip the echo. The
        # given data is still fully disclosed -- in the question, where the
        # contract requires it. Dropping the echo teaches that a derivation may
        # proceed from the question without copying it out verbatim first
        # (the maintainer, 2026-07-30), and buys back the tokens the disclosure costs.
        # Default stays True: no other stage moves.
        #
        # 2026-09-04: the `family=verified_measure_80_7` tag is gone from this
        # line. It was the generator's name with the stage index in it --
        # metadata, not mathematics, ~12 tokens per trace across all 121
        # stages, and a memorisation handle the model could key a whole stage
        # off (the maintainer, 2026-09-04: "we are leaking the meta data into the
        # trace"). Nothing reads it here: every breadth record carries
        # `cert_payload` with `family`, and the `given: family=` fallbacks in
        # the calculus/ml_math/linear_algebra/abstract_algebra oracles run only
        # when the payload is missing. A stage that does not restate its
        # surface keeps the `given:` line the trace grammar requires
        # (`traces/strategy.py::_REQUIRED_PREFIXES`) and names the data
        # record, `P0`, the same label `claim:` declares below and the
        # question already states in full.
        restate = data.get("restate_surface", True)
        # The envelope, 2026-09-04. It used to be nine lines of machinery
        # around the derivation: `given: family=<generator>`, `route:
        # verified_goal`, `claim: P0 finite_data declared`, `prove_leaf: L_mea
        # verified_goal`, `check: verified_goal recompute leaf=L_mea via
        # verified_measure_probability_exact`, `verified_by: L_mea <-
        # verified_measure_probability_exact`. Every one of those named the
        # generator, the certification oracle, or a per-band leaf label --
        # metadata the model can key a stage off and 60-110 tokens of a 512
        # budget that carried no mathematics (the maintainer, 2026-09-04: "we are
        # leaking the meta data into the trace"). What remains is what the
        # trace grammar (`traces/strategy.py`) requires and what says
        # something mathematical: the givens, the objective, the case branch
        # (a real hidden choice the contract requires disclosed), the
        # techniques applied (the check op names), the derivation, and one
        # `check:` line. The oracle still recomputes every check from
        # `cert_payload`; nothing on the trace ever fed it.
        #
        # `check: recompute` is the grammar's required check line with the
        # oracle's name removed. It is the one residual ceremony line; the
        # honest alternative -- an in-trace re-derivation per op -- is 121
        # renderers of work and a token budget these stages do not have.
        steps = (
            _step(f"given: {data['surface']}" if restate else "given: P0", "given"),
            _step(f"goal: {render_goal(data['checks'])}", "goal"),
            # `case:` names the value regime. Every training draw is `standard`
            # (the edge lanes are reachable only by explicit problem_type), so
            # the line is emitted only when it says something (2026-09-04).
            *(() if data["case"] == "standard" else (_step(f"case: {data['case']}", "case"),)),
            _step(f"route: {render_route(data['checks'])}", "route"),
            *(_step(line, _line_kind(line)) for line in self.generate_reasoning(data)),
            _step("check: recompute", "check"),
            _step(f"answer: {answer}", "answer"),
        )
        return Problem(
            question_template=_question(self._spec.title, _case(selected), rng, data) + _answer_key(data),
            steps=steps,
            answer=answer,
            stage=self._spec.stage,
            domain=self._spec.domain,
            problem_type=self._spec.problem_type,
            difficulty=difficulty,
            symbolic_answer=answer,
            cert_payload=encoded,
        )


def _answer_key(data: dict) -> str:
    """`` Answer a, b or c.`` when the builder's answer is one of fixed words.

    A builder sets ``answer_options`` when its answer is a verdict word the question
    would not otherwise name, so the question fixes the answer form. Empty otherwise.
    """
    options = data.get("answer_options")
    if not options:
        return ""
    words = [str(option) for option in options]
    listed = words[0] if len(words) == 1 else ", ".join(words[:-1]) + " or " + words[-1]
    return f" Answer {listed}."


def _specs_for_root(root: int) -> tuple[_Spec, ...]:
    specs: list[_Spec] = []
    stage_configs = [
        (stage, config)
        for stage, config in SUBSTAGE_CONFIGS.items()
        if "." in stage and stage.replace(".", "").isdigit() and config.parent_stage == root
        # Sibling stages (generators/verified_goal_siblings.py) share the root
        # but not this builder: their ids would fall through to a wrong branch.
        and stage not in SIBLING_STAGE_IDS
    ]
    for stage, config in sorted(stage_configs, key=lambda item: tuple(int(part) for part in item[0].split("."))):
        specs.append(
            _Spec(
                stage=stage,
                registry=_registry_name(stage),
                class_name=_safe_class_name(stage),
                title=config.name,
                domain=_domain(config),
                problem_type=_problem_type(stage, config.name),
            )
        )
    return tuple(specs)


def _register(spec: _Spec) -> None:
    cls = type(
        spec.class_name,
        (_VerifiedGoalBreadthBase,),
        {"__module__": __name__, "_spec": spec, "__doc__": f"Generator for {spec.stage}: {spec.title}."},
    )
    globals()[spec.class_name] = GeneratorRegistry.register(spec.registry)(cls)
    __all__.append(spec.class_name)


def register_root(root: int, builder: Callable) -> None:
    """Register a stage cluster: wire its data builder and register every one of
    its substage generators. Cluster modules (one per file, no shared-file churn)
    call this at import time. Idempotent per root."""

    if root in _DATA_BUILDERS:
        return
    _DATA_BUILDERS[root] = builder
    for spec in _specs_for_root(root):
        _register(spec)


register_root(71, _analysis71_data)
