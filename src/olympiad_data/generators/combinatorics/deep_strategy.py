"""Stage 15/20 combinatorics expansion generators."""

from __future__ import annotations

import math
import random
from dataclasses import dataclass
from typing import Callable, Optional

from olympiad_data.core.types import Domain
from olympiad_data.generators.base import Problem, ProblemGenerator, ReasoningStep
from olympiad_data.generators.registry import GeneratorRegistry
from olympiad_data.generators.trace_dsl import Trace

__all__: list[str] = []


_EDGE_N = (0, 1, 2, 3, 4, 5, 9, 10, 11, 99, 100)

# D-74 instance bounds (maintainer go-ahead 2026-10-06; W-GEN, measured 2026-10-06): the worst DSL trace stays under
# the 512-token ceiling of the d512 seed (StarCoder2 tokenizer); the Lean statements of 15.11 and 15.13 are
# closed forms (`numDerangements`, `centralBinom`) that check at the import floor up to n = 30.
NOT_FIRST_MAX_N = 26
DERANGEMENT_MAX_N = 11
CATALAN_MAX_N = 22


def _step(content: str, operation: str) -> ReasoningStep:
    return ReasoningStep(content=content, operation=operation)


#: The mathematical objective of each band-20 stage. Until 2026-09-04 every
#: stage printed `goal: combinatorics_proof_leaf` -- the generator lane's name,
#: byte-identical across the band and naming nothing the derivation computes.
_GOALS_20 = {
    "20.1": "n!",
    "20.2": "|X/G|",
    "20.3": "|X/G|",
    "20.4": "χ(C_n,k)",
    "20.5": "∃ matching",
    "20.6": "Σdeg",
    "20.7": "R(3,3)",
    "20.8": "[x^n](1−x)^(−k)",
    "20.9": "q(n)",
    "20.10": "C_n",
    "20.11": "E[X]",
    "20.12": "max",
    "20.13": "n mod 2",
    "20.14": "C(n,k)",
    "20.15": "|[1,n]|",
}


def _route(strategy_key: str) -> ReasoningStep:
    """Canonical tactic-routing line (replaces the old ``legal_transform:``/
    ``signals:`` liturgy). ``strategy_key`` is already a SUPPORTED_STRATEGY_KEYS
    snake_case token, so the payload is pure symbol — no prose to scrub."""
    return _step(f"route: {strategy_key}", "route")


def _fmt(value: int) -> str:
    return f"{value:,}"


def _choose_n(rng: random.Random, *, edge: bool, small: int = 8) -> int:
    if edge:
        return rng.choice(_EDGE_N)
    return rng.randint(3, small)


def _derangements(n: int) -> int:
    if n == 0:
        return 1
    if n == 1:
        return 0
    a, b = 1, 0
    for k in range(2, n + 1):
        a, b = b, (k - 1) * (a + b)
    return b


def _catalan(n: int) -> int:
    return math.comb(2 * n, n) // (n + 1)


def _restricted_one_forbidden(n: int) -> int:
    if n == 0:
        return 1
    return math.factorial(n) - math.factorial(n - 1)


def _stars(total: int, boxes: int) -> int:
    if boxes <= 0:
        return 0
    return math.comb(total + boxes - 1, boxes - 1)


def _cycle_colorings(colors: int, length: int) -> int:
    if length <= 0:
        return 1
    total_fixed = sum(colors ** math.gcd(length, rotation) for rotation in range(length))
    return total_fixed // length


def _rotation_fixed_counts(colors: int, length: int) -> tuple[int, ...]:
    return tuple(colors ** math.gcd(length, rotation) for rotation in range(length))


def _rotation_ledger(colors: int, length: int) -> tuple[str, int, int]:
    fixed_counts = _rotation_fixed_counts(colors, length)
    fixed_terms = ";".join(f"r{rotation}:{_fmt(count)}" for rotation, count in enumerate(fixed_counts))
    fixed_sum = sum(fixed_counts)
    orbit_count = fixed_sum // length
    return fixed_terms, fixed_sum, orbit_count


def _distinct_partitions(total: int) -> int:
    if total < 0:
        return 0
    dp = [0] * (total + 1)
    dp[0] = 1
    for part in range(1, total + 1):
        for value in range(total, part - 1, -1):
            dp[value] += dp[value - part]
    return dp[total]


def _question(rng: random.Random, templates: tuple[str, ...], **kwargs: object) -> str:
    return rng.choice(templates).format(**kwargs)


@dataclass(frozen=True, slots=True)
class _Spec:
    stage: str
    registry: str
    class_name: str
    title: str
    strategy: str
    cue: str
    problem_types: tuple[str, ...]
    builder: Callable[["_Spec", str, random.Random], Problem]


class _DeepCombinatoricsBase(ProblemGenerator):
    _spec: _Spec

    @property
    def stage(self) -> str:
        return self._spec.stage

    @property
    def domain(self) -> Domain:
        return Domain.COMBINATORICS

    @property
    def problem_types(self) -> list[str]:
        return list(self._spec.problem_types)

    def generate_reasoning(self, problem_data):
        return ()

    def generate(self, problem_type: Optional[str] = None, difficulty: float = 1.0, *, max_digits=None, min_digits=None, **kwargs) -> Problem:
        rng = kwargs.get("_rng", random)
        selected = problem_type or rng.choice(self._spec.problem_types)
        if selected not in self._spec.problem_types:
            raise ValueError(f"unsupported problem_type {selected!r}; expected one of {self._spec.problem_types!r}")
        return self._spec.builder(self._spec, selected, rng)


def _problem(
    *,
    question: str,
    steps: tuple[ReasoningStep, ...],
    answer: str,
    stage: str,
    problem_type: str,
    numeric_answer: float | None = None,
) -> Problem:
    return Problem(
        question_template=question,
        steps=steps,
        answer=answer,
        stage=stage,
        domain=Domain.COMBINATORICS,
        problem_type=problem_type,
        difficulty=1.0,
        numeric_answer=numeric_answer,
        symbolic_answer=answer,
    )


def _binom_show(n: int, r: int) -> tuple[str, int]:
    """(display string for C(n,r) with visible factorial work, value)."""
    v = math.comb(n, r)
    if r <= 0 or r >= n:
        return (f"C({_fmt(n)},{_fmt(r)}) = {_fmt(v)}", v)
    num_terms = "·".join(_fmt(n - i) for i in range(r))
    den_terms = "·".join(_fmt(i) for i in range(1, r + 1))
    num = 1
    for i in range(r):
        num *= (n - i)
    den = math.factorial(r)
    return (f"C({_fmt(n)},{_fmt(r)}) = {num_terms}/({den_terms}) = {_fmt(num)}/{_fmt(den)} = {_fmt(v)}", v)


def _stage15_builder(spec: _Spec, selected: str, rng: random.Random) -> Problem:
    """Stages 15.10-15.18, 2026-07-19 grammar rewrite (band A, deep_strategy).

    The abstract "{title}: formula lane for n=,k=" meta-questions become concrete
    word problems; the min(n,10)/min(n,20) SILENT CLAMPS that made answers
    wrong-as-posed are DELETED (honest sampling bounds replace them); the k decoy
    is removed where unused; every big count is computed with visible work. The
    formula/edge/small_oracle/witness lane axis is retired to sampling strata.
    """
    stage = spec.stage
    return {
        "15.10": _c15_10, "15.11": _c15_11, "15.12": _c15_12, "15.13": _c15_13,
        "15.14": _c15_14, "15.15": _c15_15, "15.16": _c15_16, "15.17": _c15_17,
        "15.18": _c15_18,
    }[stage](spec, selected, rng)


def _c15_10(spec, selected, rng):
    # D-74: `decide` over n! permutations (the Lean lane) fits the 10 s kernel budget up to n = 7; 60% of draws
    # stay there (STYLE §6.4: the Lean block's exclude may drop at most half), the rest only Python admits.
    n = rng.randint(3, 7) if rng.random() < 0.6 else rng.randint(8, NOT_FIRST_MAX_N)
    ans = math.factorial(n) - math.factorial(n - 1)
    q = _question(rng, (
        "{n} runners finish a race. How many finishing orders keep runner A out of first place?",
        "In how many ways can {n} runners finish so that A is not first?",
        "{n} people line up. How many orderings do NOT put A in the first position?",
        "Count the finishing orders of {n} runners with A not in first place.",
    ), n=n)
    t = Trace(q)
    t.given(f"{n} runners, A ∉ slot 1")
    t.goal("count orders")
    t.route("complement")
    t.eval(f"total = {n}! = {_fmt(math.factorial(n))}")
    t.eval(f"bad (A first) = {n - 1}! = {_fmt(math.factorial(n - 1))}")
    t.eval(f"{_fmt(math.factorial(n))}−{_fmt(math.factorial(n - 1))} = {_fmt(ans)}")
    t.check(f"direct: slot 1 has {n - 1} choices, rest {n - 1}! → {n - 1}·{_fmt(math.factorial(n - 1))} = {_fmt(ans)} ✓")
    t.answer(_fmt(ans))
    return _problem(question=q, steps=t.build(), answer=_fmt(ans), stage=spec.stage, problem_type=selected, numeric_answer=float(ans))


def _c15_11(spec, selected, rng):
    n = rng.randint(3, DERANGEMENT_MAX_N)
    ans = _derangements(n)
    q = _question(rng, (
        "{n} letters go into {n} addressed envelopes. In how many ways does no letter reach its own envelope?",
        "Count the derangements of {n} items (no item in its own place).",
        "{n} guests each grab a hat at random. In how many ways does nobody get their own hat?",
        "How many permutations of {n} elements have no fixed point?",
    ), n=n)
    t = Trace(q)
    t.given(f"{n} letters, {n} envelopes, ∀i letter i ∉ envelope i")
    t.goal(f"D_{n}")
    t.use("recurrence", "Dₙ = (n−1)(Dₙ₋₁+Dₙ₋₂), D₁=0, D₂=1")
    ds = [1, 0]  # D0, D1
    for m in range(2, n + 1):
        ds.append((m - 1) * (ds[-1] + ds[-2]))
    pieces = [f"D_{m} = {m - 1}({_fmt(ds[m - 1])}+{_fmt(ds[m - 2])}) = {_fmt(ds[m])}" for m in range(3, n + 1)]
    if n >= 3:
        for j in range(0, len(pieces), 2):
            t.eval("; ".join(pieces[j:j + 2]))
    # inclusion-exclusion cross-check
    ie_terms = "".join(f"{'−' if i % 2 else '+' if i else ''}{n}!/{_fmt(math.factorial(i))}" for i in range(n + 1))
    ie_vals = [math.factorial(n) // math.factorial(i) for i in range(n + 1)]
    ie_sum = "".join(f"{'−' if i % 2 else '+' if i else ''}{_fmt(ie_vals[i])}" for i in range(n + 1))
    t.check(f"IE: {ie_sum.lstrip('+')} = {_fmt(ans)} ✓")
    t.answer(_fmt(ans))
    return _problem(question=q, steps=t.build(), answer=_fmt(ans), stage=spec.stage, problem_type=selected, numeric_answer=float(ans))


def _c15_12(spec, selected, rng):
    roll = rng.random()
    if roll < 0.15:  # k=0 stratum
        total = rng.randint(1, 9)
        q = _question(rng, (
            "How many ways can {t} identical balls go into 0 boxes?",
            "Count the nonnegative solutions with 0 variables summing to {t}.",
        ), t=total)
        tr = Trace(q)
        tr.given(f"0 boxes summing to {total}")
        tr.goal("# solutions")
        tr.route("box_gate")
        tr.gate(f"0 boxes, total {total} > 0 ✗")
        tr.qed(f"0 boxes ∧ total={total}>0 → count = 0")
        tr.answer("0")
        return _problem(question=q, steps=tr.build(), answer="0", stage=spec.stage, problem_type=selected, numeric_answer=0.0)
    boxes = rng.randint(2, 5)
    total = rng.randint(3, 12)
    names = "abcde"[:boxes]
    sum_expr = "+".join(names)
    if roll < 0.55:  # bounded stratum: first var <= bound
        bound = rng.randint(0, total - 1)
        # C(total+boxes-1,boxes-1) - C(total-(bound+1)+boxes-1, boxes-1)
        base_disp, base_v = _binom_show(total + boxes - 1, boxes - 1)
        over = total - (bound + 1)
        over_disp, over_v = _binom_show(over + boxes - 1, boxes - 1)
        ans = base_v - over_v
        q = _question(rng, (
            "How many nonnegative integer solutions does ${se}={t}$ have with ${n0}\\le {b}$?",
            "Count nonnegative solutions of ${se}={t}$ subject to ${n0}\\le {b}$.",
        ), se=sum_expr, t=total, n0=names[0], b=bound)
        tr = Trace(q)
        tr.given(f"{sum_expr}={total}, {names[0]}≤{bound}, {names}≥0")
        tr.goal("# solutions")
        tr.use(f"stars_bars_IE({total},{boxes})", f"count(all) − count({names[0]}≥{bound + 1})")
        tr.eval(f"all: {base_disp}")
        tr.eval(f"{names[0]}≥{bound + 1}: {over_disp}")
        tr.eval(f"{_fmt(base_v)}−{_fmt(over_v)} = {_fmt(ans)}")
        tr.check(f"{names[0]}≥{bound + 1} ↦ {names[0]}'={names[0]}−{bound + 1}≥0 (shift bijection) ✓")
        tr.answer(_fmt(ans))
        return _problem(question=q, steps=tr.build(), answer=_fmt(ans), stage=spec.stage, problem_type=selected, numeric_answer=float(ans))
    disp, ans = _binom_show(total + boxes - 1, boxes - 1)
    q = _question(rng, (
        "How many nonnegative integer solutions does ${se}={t}$ have?",
        "Count the nonnegative integer solutions of ${se}={t}$.",
        "In how many ways can {t} identical balls be placed into {b} distinct boxes?",
    ), se=sum_expr, t=total, b=boxes)
    tr = Trace(q)
    tr.given(f"{sum_expr}={total}, {names}≥0")
    tr.goal("# solutions")
    tr.use(f"stars_bars({total},{boxes})", f"C({total}+{boxes}−1, {boxes}−1) = C({total + boxes - 1},{boxes - 1})")
    tr.eval(disp)
    small_disp, small_v = _binom_show(total + 1, 1)
    tr.check(f"2-box case {names[0]}+{names[1]}={total} → {total + 1} = C({total + 1},1) ✓")
    tr.answer(_fmt(ans))
    return _problem(question=q, steps=tr.build(), answer=_fmt(ans), stage=spec.stage, problem_type=selected, numeric_answer=float(ans))


def _c15_13(spec, selected, rng):
    n = rng.randint(2, CATALAN_MAX_N)
    ans = _catalan(n)
    q = _question(rng, (
        "How many Dyck paths have {n} up-steps and {n} down-steps (never dipping below the start)?",
        "Count the balanced sequences of {n} up and {n} down steps that never go below 0.",
        "How many ways can {n} pairs of parentheses be matched correctly?",
        "Count the {n}-step mountain ranges (Catalan paths of semilength {n}).",
    ), n=n)
    t = Trace(q)
    t.given(f"Dyck paths, {n} up + {n} down, prefix ≥ 0")
    t.goal("count paths")
    cdisp, cval = _binom_show(2 * n, n)
    t.use(f"catalan({n})", f"C_{n} = C({2 * n},{n})/({n}+1)")
    t.eval(f"{cdisp}")
    t.eval(f"{_fmt(cval)}/{n + 1} = {_fmt(ans)}")
    conv = "+".join(f"{_fmt(_catalan(i))}·{_fmt(_catalan(n - 1 - i))}" for i in range(n)) if n <= 6 else ""
    if conv:
        t.check(f"C_{n} = {conv} = {_fmt(ans)} ✓")
    else:
        t.check(f"{_fmt(cval)} = {n + 1}·{_fmt(ans)} ✓")
    t.answer(_fmt(ans))
    return _problem(question=q, steps=t.build(), answer=_fmt(ans), stage=spec.stage, problem_type=selected, numeric_answer=float(ans))


def _c15_14(spec, selected, rng):
    n = rng.randint(2, 12)  # clamp DIES
    k = rng.randint(2, 4)
    disp, ans = _binom_show(n + k - 1, k - 1)
    q = _question(rng, (
        "What is the coefficient of $x^{{{n}}}$ in $(1-x)^{{-{k}}}$?",
        "Find $[x^{{{n}}}]\\,(1-x)^{{-{k}}}$.",
        "Extract the coefficient of $x^{{{n}}}$ in the expansion of $(1-x)^{{-{k}}}$.",
    ), n=n, k=k)
    t = Trace(q)
    t.given(f"[x^{n}] (1−x)^(−{k})")
    t.goal("coefficient")
    t.use("neg_binom", f"[xⁿ](1−x)⁻ᵏ = C(n+k−1, k−1); here C({n}+{k}−1, {k}−1) = C({n + k - 1},{k - 1})")
    t.eval(disp)
    sm_disp, sm_v = _binom_show(1 + k - 1, k - 1)
    t.check(f"[x¹](1−x)⁻{k} = C({k},{k - 1}) = {_fmt(math.comb(k, k - 1))} ✓")
    t.answer(_fmt(ans))
    return _problem(question=q, steps=t.build(), answer=_fmt(ans), stage=spec.stage, problem_type=selected, numeric_answer=float(ans))


def _c15_15(spec, selected, rng):
    roll = rng.random()
    if roll < 0.15:  # expected fixed points stratum
        n = rng.randint(2, 12)
        q = _question(rng, (
            "A random permutation of {n} elements is chosen. What is the expected number of fixed points?",
            "On average, how many elements does a random permutation of {n} leave in place?",
        ), n=n)
        t = Trace(q)
        t.given(f"random permutation of {n}, Xᵢ=[i fixed]")
        t.goal("E[Σ Xᵢ]")
        t.use("linearity", "E[Σ Xᵢ] = Σ E[Xᵢ]")
        t.eval(f"E[Xᵢ] = 1/{n}")
        t.eval(f"{n}·1/{n} = 1")
        t.check(f"{n}·(1/{n}) = 1 ✓")
        t.answer("1")
        return _problem(question=q, steps=t.build(), answer="1", stage=spec.stage, problem_type=selected, numeric_answer=1.0)
    if rng.random() < 0.5:  # dice, n multiple of 6 (>=12 so E>=2; E=1 stays the fixed-point stratum)
        n = 6 * rng.randint(2, 6)
        face = rng.randint(1, 6)
        e = n // 6
        q = _question(rng, (
            "Roll {n} fair dice. What is the expected number of dice showing a {f}?",
            "You roll {n} fair six-sided dice. On average, how many show {f}?",
        ), n=n, f=face)
        t = Trace(q)
        t.given(f"{n} dice, Xᵢ=[die i shows {face}]")
        t.goal("E[Σ Xᵢ]")
        t.use("linearity", "E[Σ Xᵢ] = Σ E[Xᵢ]")
        t.eval("E[Xᵢ] = 1/6")
        t.eval(f"{n}·1/6 = {e}")
        t.check(f"6·{e} = {n} ✓")
        t.answer(str(e))
        return _problem(question=q, steps=t.build(), answer=str(e), stage=spec.stage, problem_type=selected, numeric_answer=float(e))
    n = 2 * rng.randint(2, 10)  # coins, n even (>=4 so E>=2)
    e = n // 2
    q = _question(rng, (
        "Flip {n} fair coins. What is the expected number of heads?",
        "You toss {n} fair coins. On average, how many come up heads?",
    ), n=n)
    t = Trace(q)
    t.given(f"{n} coins, Xᵢ=[coin i heads]")
    t.goal("E[Σ Xᵢ]")
    t.use("linearity", "E[Σ Xᵢ] = Σ E[Xᵢ]")
    t.eval("E[Xᵢ] = 1/2")
    t.eval(f"{n}·1/2 = {e}")
    t.check(f"2·{e} = {n} ✓")
    t.answer(str(e))
    return _problem(question=q, steps=t.build(), answer=str(e), stage=spec.stage, problem_type=selected, numeric_answer=float(e))


def _c15_16(spec, selected, rng):
    n = rng.randint(4, 9)
    d = rng.randint(2, n - 1)
    infeasible = (n * d) % 2 == 1
    if rng.random() < 0.2 and not infeasible:
        # force an odd-sum infeasible sample within legal degree bound
        for cand_d in range(2, n):
            if (n * cand_d) % 2 == 1:
                d = cand_d
                infeasible = True
                break
    q = _question(rng, (
        "Can a simple graph have {n} vertices each of degree {d}? If so, how many edges?",
        "Is a {d}-regular simple graph on {n} vertices possible? If yes, give its edge count.",
        "Does a simple graph with {n} vertices, all of degree {d}, exist? How many edges would it have?",
    ), n=n, d=d)
    t = Trace(q)
    t.given(f"{n} vertices, each degree {d}, simple")
    t.goal("edges ∨ infeasible")
    t.route("degree_feasibility")
    t.gate(f"{d} ≤ {n}−1 ✓")
    t.eval(f"Σdeg = {n}·{d} = {n * d}")
    if infeasible:
        t.gate(f"2∣{n * d}? {n * d} = 2·{(n * d) // 2}+1 ✗")
        t.qed("odd degree sum → no graph")
        t.answer("infeasible")
        return _problem(question=q, steps=t.build(), answer="infeasible", stage=spec.stage, problem_type=selected)
    ans = n * d // 2
    t.gate(f"2∣{n * d} ✓")
    t.eval(f"edges = {n * d}/2 = {ans}")
    t.check(f"2·{ans} = {n * d} ✓")
    t.answer(str(ans))
    return _problem(question=q, steps=t.build(), answer=str(ans), stage=spec.stage, problem_type=selected, numeric_answer=float(ans))


def _c15_17(spec, selected, rng):
    n = rng.randint(3, 20)
    ans = 2 * (n - 1)
    q = _question(rng, (
        "What is the sum of all vertex degrees in a tree with {n} vertices?",
        "A tree has {n} vertices. What is the total of its vertex degrees?",
        "Find the degree sum of any tree on {n} vertices.",
    ), n=n)
    t = Trace(q)
    t.given(f"tree, {n} vertices")
    t.goal("Σ degrees")
    t.use(f"tree({n})", f"edges = {n}−1 = {n - 1}")
    t.use("handshake", f"Σdeg = 2·{n - 1} = {ans}")
    t.check(f"path witness: 2·1+{n - 2}·2 = 2+{2 * (n - 2)} = {ans} ✓")
    t.answer(str(ans))
    return _problem(question=q, steps=t.build(), answer=str(ans), stage=spec.stage, problem_type=selected, numeric_answer=float(ans))


def _c15_18(spec, selected, rng):
    n = rng.randint(4, 20)
    ans = n // 2
    q = _question(rng, (
        "From {n} points, how many pairwise-disjoint pairs can be formed at most?",
        "What is the maximum number of disjoint pairs among {n} points?",
        "Given {n} people, what is the largest number of disjoint pairs (a matching) you can form?",
    ), n=n)
    t = Trace(q)
    t.given(f"{n} points, pairs pairwise disjoint")
    t.goal("max # pairs")
    t.route("extremal_bound")
    t.rw(f"2k ≤ {n} → k ≤ {n}/2 → k ≤ {ans}")
    wit = ",".join(f"{{{2 * i + 1},{2 * i + 2}}}" for i in range(ans))
    leftover = "" if n % 2 == 0 else f", point {n} unused"
    t.wit(f"{wit} → {ans} pairs{leftover}")
    t.check(f"2·{ans} = {2 * ans} ≤ {n} ✓; 2·{ans + 1} = {2 * (ans + 1)} > {n} ✗")
    t.answer(str(ans))
    return _problem(question=q, steps=t.build(), answer=str(ans), stage=spec.stage, problem_type=selected, numeric_answer=float(ans))


def _stage20_builder(spec: _Spec, selected: str, rng: random.Random) -> Problem:
    edge = selected == "edge"
    n = _choose_n(rng, edge=edge, small=7)
    colors = rng.choice((1, 2, 3, 4)) if not edge else rng.choice((1, 2, 9, 10))
    vertices = max(1, n)
    branch_shape = selected if selected in {"precondition", "case_split", "witness", "boundary"} else rng.choice(
        ("precondition", "case_split", "witness", "boundary")
    )
    if spec.stage == "20.1":
        n = min(n, 8)
        vertices = max(1, n)
        answer_value = math.factorial(n)
        leaf = f"check_overcount: rook_placements(n={_fmt(n)})=n!={_fmt(answer_value)}"
    elif spec.stage == "20.2":
        n = max(1, min(n, 8))
        length = n
        fixed_terms, fixed_sum, answer_value = _rotation_ledger(colors, length)
        leaf = (
            f"model_as: burnside_fixed(length={length}, colors={colors}, "
            f"fixed=[{fixed_terms}])=avg=({_fmt(fixed_sum)})/{length}={_fmt(answer_value)}"
        )
    elif spec.stage == "20.3":
        n = max(1, min(n, 6))
        length = n
        fixed_terms, fixed_sum, answer_value = _rotation_ledger(colors, length)
        divisors = ",".join(str(d) for d in range(1, length + 1) if length % d == 0)
        leaf = (
            f"model_as: polya_cycle_index_lite(length={length}, divisors={{{divisors}}}, "
            f"rotation_fixed=[{fixed_terms}])=orbit_count=({_fmt(fixed_sum)})/{length}={_fmt(answer_value)}"
        )
    elif spec.stage == "20.4":
        n = max(1, min(n, 12))
        length = n
        answer_value = 0 if colors == 1 and length > 1 else (colors - 1) ** length + (colors - 1) * ((-1) ** length)
        leaf = f"model_as: cycle_coloring(length={length}, colors={colors}); odd_even_branch=explicit"
    elif spec.stage == "20.5":
        n = rng.choice((1, 2, 3, 4, 5, 6)) if edge else rng.randint(2, 6)
        colors = rng.choice((1, 2, 3, 4, 5, 6)) if edge else rng.randint(2, 6)
        left = n
        right = colors
        answer_value = int(left <= right)
        leaf = (
            f"model_as: hall_bipartite(left_size={left}, right_size={right}); "
            f"hall_condition={'holds' if left <= right else 'fails'}; deficient_subset_size={left if left > right else 0}"
        )
    elif spec.stage == "20.6":
        degree_sum = 2 * max(0, vertices - 1)
        answer_value = degree_sum
        prufer_len = max(0, vertices - 2)
        leaf = f"model_as: prufer_degree(vertices={vertices}, prufer_length={prufer_len}); degree_sum=2n-2={_fmt(degree_sum)}"
    elif spec.stage == "20.7":
        answer_value = 6
        leaf = "construct: R(3,3)_seed=mono_triangle_forced_in_K6"
    elif spec.stage == "20.8":
        n = min(n, 20)
        total = n
        answer_value = _stars(total, max(1, colors))
        leaf = f"recurrence_state: coeff([x^{total}](1-x)^(-{max(1, colors)}))={_fmt(answer_value)}"
    elif spec.stage == "20.9":
        n = min(n, 20)
        total = n
        answer_value = _distinct_partitions(total)
        leaf = f"bijection: distinct_partitions↔odd_part_partitions(total={_fmt(total)})=count={_fmt(answer_value)}"
    elif spec.stage == "20.10":
        n = min(n, 10)
        total = n
        answer_value = _catalan(total)
        leaf = f"bijection: reflection_principle(n={total})=Catalan={_fmt(answer_value)}"
    elif spec.stage == "20.11":
        answer_value = max(0, colors - 1)
        leaf = f"bound: expectation={_fmt(answer_value)}; existence_from_average=true"
    elif spec.stage == "20.12":
        answer_value = max(0, vertices - 1)
        leaf = f"construct: extremal_witness=upper_bound={_fmt(answer_value)}"
    elif spec.stage == "20.13":
        answer_value = n % 2
        leaf = f"invariant: parity_coloring=invariant={answer_value}"
    elif spec.stage == "20.14":
        answer_value = math.comb(max(n, 0), min(max(colors, 0), max(n, 0))) if 0 <= colors <= n else 0
        leaf = "bijection: forward_map∧inverse_map=declared"
    elif spec.stage == "20.15":
        n = max(1, min(n, 10))
        answer_value = n
        leaf = "assemble: target <- {L1,L2}"
    else:
        raise ValueError(spec.stage)
    if spec.stage == "20.15":
        graph_shape = rng.choice(("chain", "fork", "independent_merge", "contradiction_gate"))
        if graph_shape == "chain":
            dependency_steps = (
                _step("depends_on: L1 <- {P0}", "depends_on"),
                _step("depends_on: L2 <- {L1}", "depends_on"),
                _step("check: deps={L1,L2}; graph=chain; branches_exhaustive=single", "check"),
            )
        elif graph_shape == "fork":
            dependency_steps = (
                _step("depends_on: L1 <- {P0}", "depends_on"),
                _step("depends_on: L2 <- {P0}", "depends_on"),
                _step("check: deps={L1,L2}; graph=fork; branches_exhaustive=single", "check"),
            )
        elif graph_shape == "independent_merge":
            dependency_steps = (
                _step("depends_on: L1 <- {P0}", "depends_on"),
                _step("depends_on: L2 <- {P0}", "depends_on"),
                _step("check: deps={L1,L2}; graph=independent_merge; merge_node=target", "check"),
            )
        else:
            dependency_steps = (
                _step("depends_on: L1 <- {P0}", "depends_on"),
                _step("depends_on: L2 <- {L1}", "depends_on"),
                _step("check: deps={L1,L2}; graph=contradiction_gate; bad_count_refuted=false", "check"),
            )
        proof_steps = (
            _step("claim: P0 count_objects_and_constraints", "claim"),
            _step(
                f"lemma: L1 finite interval representation lower=1 upper={_fmt(answer_value)} cardinality={_fmt(answer_value)}",
                "lemma",
            ),
            dependency_steps[0],
            _step(
                f"lemma: L2 finite interval count n={_fmt(n)} value={_fmt(answer_value)}",
                "lemma",
            ),
            dependency_steps[1],
            _step("verified_by: L1 <- combinatorics_interval_cardinality", "verified_by"),
            _step("verified_by: L2 <- combinatorics_exact_count", "verified_by"),
            _step(leaf, "assemble"),
            dependency_steps[2],
        )
    else:
        if branch_shape == "precondition":
            branch_step = _step(
                f"precondition_check: finite_objects; n={_fmt(n)}; colors={_fmt(colors)}; legal_parameters=true",
                "precondition_check",
            )
        elif branch_shape == "case_split":
            branch_step = _step(
                f"case: small_edge={'true' if edge else 'false'}; zero_or_one={'true' if n in (0, 1) or colors == 1 else 'false'}",
                "case",
            )
        elif branch_shape == "witness":
            branch_step = _step(
                f"construct: witness_ledger={spec.cue}; equality_case={'possible' if answer_value in (0, 1) else 'not_forced'}",
                "construct",
            )
        else:
            branch_step = _step(
                f"excluded_cases: n<0 impossible; colors<1 impossible; current_boundary={'hit' if edge else 'interior'}",
                "excluded_cases",
            )
        proof_steps = (
            branch_step,
            _step(leaf, leaf.split(":", 1)[0]),
            # 2026-09-04: two constant lines used to follow the leaf --
            # `check_overcount: small_case_formula_oracle=audited` and
            # `construct: witness_or_deficient_subset=recorded_on_claim`. They
            # named the oracle and a `claim:` line that no longer exists, and
            # were byte-identical on every draw of every stage in this branch.
            _step(f"check: final value={_fmt(answer_value)}", "check"),
        )
    if spec.stage == "20.7":
        proof_steps = (
            _step("precondition_check: two_coloring_K6_edges; targets=K3_red∨K3_blue", "precondition_check"),
            _step("construct: K5_witness=two_coloring_no_mono_triangle", "construct"),
            _step(leaf, "construct"),
            _step("check_overcount: five_neighbor_pigeonhole⇒3_same_color_edges", "check_overcount"),
            _step("check: match_color⇒triangle_closed; opposite⇒other_triangle_closed", "check"),
            _step(f"check: lower={_fmt(answer_value)}; upper={_fmt(answer_value)}; R(3,3)={_fmt(answer_value)}", "check"),
        )
        steps = (
            _step("given: theorem=R(3,3); red_clique_size=3; blue_clique_size=3", "given"),
            _step("goal: R(3,3)", "goal"),
            _route(spec.strategy),
            *proof_steps,
            _step(f"answer: {_fmt(answer_value)}", "answer"),
        )
        question = _question(
            rng,
            (
                "Certify the Ramsey seed theorem value R(3,3).",
                "Find R(3,3) and expose both the K5 witness and K6 forcing check.",
                "Audit the Ramsey/Turan seed leaf for the theorem R(3,3).",
                "Close the Ramsey seed proof leaf by computing R(3,3).",
                "What is R(3,3)? Certify it with a K5 witness and a K6 pigeonhole forcing argument.",
                "Determine R(3,3), showing both the lower-bound coloring and the upper-bound forcing check.",
                "Compute the Ramsey number R(3,3) and verify its seed proof leaf.",
                "Resolve R(3,3) by pairing an extremal K5 witness with the forced-triangle argument on K6.",
            ),
        )
    else:
        steps = (
            _step(f"given: n={_fmt(n)}, colors={_fmt(colors)}", "given"),  # `family=` dropped 2026-09-04: route: already names the strategy,
            _step(f"goal: {_GOALS_20[spec.stage]}", "goal"),
            _route(spec.strategy),
            *proof_steps,
            _step(f"answer: {_fmt(answer_value)}", "answer"),
        )
        question = _question(
            rng,
            (
                "{title}: solve the audited counting problem for n={n}, colors={colors}.",
                "Choose a deep combinatorics proof shape for {title} (n={n}, colors={colors}).",
                "Find the checked count or proof witness for {title} (n={n}, colors={colors}) after handling small edges.",
                "Audit the {title} leaf with n={n} and colors={colors}.",
                "Compute {title} (n={n}, colors={colors}) after the finite preconditions are checked.",
                "Give the {title} count (n={n}, colors={colors}) and expose the equality witness lane.",
                "Resolve the {title} boundary case for n={n}, colors={colors}.",
                "Extract the {title} value (n={n}, colors={colors}) using the declared legal transform.",
                "Verify the {title} formula against a small-case ledger (n={n}, colors={colors}).",
                "Close the {title} proof leaf (n={n}, colors={colors}) without a tactic label.",
            ),
            title=spec.title,
            n=_fmt(n),
            colors=_fmt(colors),
        )
    return _problem(question=question, steps=steps, answer=_fmt(answer_value), stage=spec.stage, problem_type=selected, numeric_answer=float(answer_value))


def _register(spec: _Spec) -> None:
    cls = type(
        spec.class_name,
        (_DeepCombinatoricsBase,),
        {"_spec": spec, "__module__": __name__, "__doc__": f"Generator for substage {spec.stage}."},
    )
    GeneratorRegistry.register(spec.registry)(cls)
    globals()[spec.class_name] = cls
    __all__.append(spec.class_name)


_STAGE15 = (
    ("15.10", "restricted_permutations_15_10", "RestrictedPermutationsGenerator", "Restricted Permutations", "inclusion_exclusion_audit", "forbidden_positions"),
    ("15.11", "derangements_15_11", "DerangementsStrategyGenerator", "Derangements", "recurrence_state_selection", "fixed_point_free_permutation"),
    ("15.12", "stars_bars_bounds_15_12", "StarsBarsBoundsGenerator", "Stars and Bars with Bounds", "bijection_strategy", "weak_compositions_with_bounds"),
    ("15.13", "catalan_lattice_paths_15_13", "CatalanLatticePathsGenerator", "Catalan Recognition", "recurrence_state_selection", "recursive_non crossing_state"),
    ("15.14", "generating_function_basics_15_14", "GeneratingFunctionBasicsGenerator", "Generating Functions Basic", "recurrence_state_selection", "coefficient_extraction"),
    ("15.15", "expectation_linearity_15_15", "ExpectationLinearityGenerator", "Expectation by Linearity", "double_counting", "average_for_existence"),
    ("15.16", "degree_feasibility_15_16", "DegreeFeasibilityGenerator", "Graph Degree Feasibility", "graph_interpretation", "degree_sum_and_simple_bound"),
    ("15.17", "tree_degree_facts_15_17", "TreeDegreeFactsGenerator", "Trees and Degree Facts", "graph_interpretation", "tree_edge_degree_identity"),
    ("15.18", "extremal_construction_witness_15_18", "ExtremalConstructionWitnessGenerator", "Extremal Construction Witness", "extremal_principle", "upper_bound_plus_witness"),
)

_STAGE20 = (
    ("20.1", "rook_polynomials_board_ie_20_1", "RookPolynomialsBoardIeGenerator", "Rook Polynomials and Board IE", "inclusion_exclusion_audit", "board_forbidden_positions"),
    ("20.2", "burnside_fixed_point_20_2", "BurnsideFixedPointGenerator", "Burnside Fixed-Point Counting", "double_counting", "group_action_fixed_points"),
    ("20.3", "polya_lite_color_orbits_20_3", "PolyaLiteColorOrbitsGenerator", "Polya-Lite Color Orbits", "double_counting", "cycle_index_lite"),
    ("20.4", "graph_coloring_constraints_20_4", "GraphColoringConstraintsGenerator", "Graph Coloring with Constraints", "graph_interpretation", "path_cycle_color_cases"),
    ("20.5", "matchings_hall_lite_20_5", "MatchingsHallLiteGenerator", "Matchings and Hall-Lite", "graph_interpretation", "deficient_subset_or_matching"),
    ("20.6", "trees_prufer_degree_20_6", "TreesPruferDegreeGenerator", "Trees, Prufer-Lite, Degree Sequences", "graph_interpretation", "tree_degree_sum"),
    ("20.7", "ramsey_turan_seeds_20_7", "RamseyTuranSeedsGenerator", "Ramsey / Turan Seeds", "extremal_principle", "forced_contradiction_or_witness"),
    ("20.8", "generating_functions_ii_20_8", "GeneratingFunctionsIiGenerator", "Generating Functions II", "recurrence_state_selection", "product_to_coefficient"),
    ("20.9", "partitions_q_lite_20_9", "PartitionsQLiteGenerator", "Partitions and q-lite Products", "bijection_strategy", "partition_bijection"),
    ("20.10", "catalan_reflection_ii_20_10", "CatalanReflectionIiGenerator", "Catalan II and Reflection", "bijection_strategy", "reflection_principle"),
    ("20.11", "probabilistic_method_seeds_20_11", "ProbabilisticMethodSeedsGenerator", "Probabilistic Method Seeds", "double_counting", "expectation_implies_existence"),
    ("20.12", "extremal_combinatorics_proofs_20_12", "ExtremalCombinatoricsProofsGenerator", "Extremal Combinatorics Proofs", "extremal_principle", "upper_bound_and_construction"),
    ("20.13", "invariant_coloring_proofs_20_13", "InvariantColoringProofsGenerator", "Invariant + Coloring Proofs", "invariant_strategy", "coloring_parity_invariant"),
    ("20.14", "bijection_construction_proofs_20_14", "BijectionConstructionProofsGenerator", "Bijection Construction Proofs", "bijection_strategy", "forward_inverse_maps"),
    ("20.15", "combinatorics_multi_lemma_assembly_20_15", "CombinatoricsMultiLemmaAssemblyGenerator", "Combinatorics Multi-Lemma Assembly", "proof_assembly", "count_leaves_dependency_graph"),
)

for stage, registry, class_name, title, strategy, cue in _STAGE15:
    _register(_Spec(stage, registry, class_name, title, strategy, cue, ("formula", "edge", "small_oracle", "witness"), _stage15_builder))

for stage, registry, class_name, title, strategy, cue in _STAGE20:
    _register(_Spec(stage, registry, class_name, title, strategy, cue, ("core", "edge", "precondition", "case_split", "witness", "boundary"), _stage20_builder))
