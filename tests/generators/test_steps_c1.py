"""Independent verification of the cluster-c1 derivation renderers (stages 71-74).

Three properties are checked here, each one able to fail:

1. **Independent recompute.** For 12 substages the answer is recomputed from the
   payload's *input* fields by an implementation written here (not shared with
   either the builder or the renderer) and compared with ``problem.answer``.
   A renderer that drifts from the mathematics, or a builder that mislabels its
   own result, breaks this.
2. **Trace validity.** ``verify_strategy_trace`` accepts every emitted trace.
3. **Answer invariance.** Rendering derivation steps must not change any
   answer: the same seeds are generated with the renderer registry emptied and
   the answers must be byte-identical.
"""
from __future__ import annotations

import heapq
import random
from fractions import Fraction

import pytest

import olympiad_data.generators  # noqa: F401  (registers every generator)
import olympiad_data.generators.verified_goal_breadth as breadth
from olympiad_data.generators.registry import GeneratorRegistry
from olympiad_data.generators import verified_goal_steps as steps
from olympiad_data.traces.strategy import verify_strategy_trace

DRAWS = 200
STAGES = tuple(
    spec.stage for root in (71, 72, 73, 74) for spec in breadth._specs_for_root(root)
)


# ---------------------------------------------------------------------------
# Independent recomputation of the certified quantity, from the payload inputs
# ---------------------------------------------------------------------------


def _q(value) -> Fraction:
    if isinstance(value, list):
        return Fraction(value[0], value[1])
    return Fraction(value)


def _txt(value: Fraction) -> str:
    return str(value.numerator) if value.denominator == 1 else f"{value.numerator}/{value.denominator}"


def _poly_at(coeffs, x: Fraction) -> Fraction:
    return sum((_q(c) * x**k for k, c in enumerate(coeffs)), Fraction(0))


def _gauss(v):
    return complexish(Fraction(v[0], v[1]), Fraction(v[2], v[3]))


class complexish(tuple):
    """Exact Gaussian rational; independent of the generator's helpers."""

    def __new__(cls, re, im):
        return super().__new__(cls, (Fraction(re), Fraction(im)))

    def __add__(self, other):
        return complexish(self[0] + other[0], self[1] + other[1])

    def __sub__(self, other):
        return complexish(self[0] - other[0], self[1] - other[1])

    def __mul__(self, other):
        return complexish(
            self[0] * other[0] - self[1] * other[1],
            self[0] * other[1] + self[1] * other[0],
        )

    def conj(self):
        return complexish(self[0], -self[1])

    def mod2(self) -> Fraction:
        return self[0] * self[0] + self[1] * self[1]

    def __truediv__(self, other):
        scale = other.mod2()
        product = self * other.conj()
        return complexish(product[0] / scale, product[1] / scale)

    def text(self) -> str:
        sign = "+" if self[1] >= 0 else "-"
        return f"{_txt(self[0])}{sign}{_txt(abs(self[1]))}i"


def _least_witness(predicate, start: int = 1, limit: int = 100_000) -> int:
    n = start
    while n < limit:
        if predicate(n):
            return n
        n += 1
    raise AssertionError("no witness found")


def _recompute(stage: str, checks) -> str | None:
    """Answer recomputed from payload inputs; None when the stage is not covered."""
    check = checks[0]

    if stage == "71.2":  # least N with |a_N - L| < eps, by brute force
        p, q, r, s = check["p"], check["q"], check["r"], check["s"]
        eps = Fraction(check["eps_num"], check["eps_den"])
        limit = Fraction(p, r)
        witness = _least_witness(
            lambda n: abs(Fraction(p * n + q, r * n + s) - limit) < eps
        )
        return f"N={witness}"

    if stage == "71.3":
        worst = max(abs(_q(check["lo_coef"])), abs(_q(check["hi_coef"])))
        eps = _q(check["eps"])
        return f"N={_least_witness(lambda n: worst / n < eps)}"

    if stage == "71.5":
        coefficient = _q(check["tail_coef"])
        eps = _q(check["eps"])
        return f"N={_least_witness(lambda n: coefficient / (n + 1) < eps)}"

    if stage == "71.8":
        a, b, n = check["a"], check["b"], check["N"]
        return f"error<=1/{a * (n + 1) + b}"

    if stage == "71.10":
        n = check["N"]
        total = sum((Fraction(1, k * (k + 1)) for k in range(1, n + 1)), Fraction(0))
        return f"S_{n}={total.numerator}/{total.denominator}"

    if stage in {"72.1", "72.7"}:  # tight delta = eps/|slope|
        delta = _q(check["eps"]) / abs(_q(check["slope"]))
        return f"delta={_txt(delta)}"

    if stage == "72.5":
        product = (_poly_at(check["f_poly"], _q(check["lo"])) - _q(check["target"])) * (
            _poly_at(check["f_poly"], _q(check["hi"])) - _q(check["target"])
        )
        return "IVT_ok" if product <= 0 else "IVT_na"

    if stage == "72.6":
        points = {_q(check["lo"]), _q(check["hi"])} | {_q(x) for x in check["candidates"]}
        values = [_poly_at(check["f_poly"], x) for x in points]
        return f"min={_txt(min(values))},max={_txt(max(values))}"

    if stage == "72.9":
        nodes = [_q(x) for x in check["partition"]]
        rule = check["rule"]
        total = Fraction(0)
        for left, right in zip(nodes, nodes[1:]):
            node = left if rule == "left" else right if rule == "right" else (left + right) / 2
            total += _poly_at(check["f_poly"], node) * (right - left)
        return f"S={_txt(total)}"

    if stage == "73.2":
        z = _gauss(check["z"])
        result = complexish(1, 0)
        for _ in range(check["n"]):
            result = result * z
        return f"z^{check['n']}={result.text()}"

    if stage in {"73.1", "73.4"}:  # replay the expression tree independently
        previous = None
        for node in check["expr"]:
            def operand(item):
                return previous if item == "prev" else _gauss(item)

            if node[0] == "conj":
                previous = operand(node[1]).conj()
                continue
            left, right = operand(node[1]), operand(node[2])
            previous = {
                "add": lambda: left + right,
                "sub": lambda: left - right,
                "mul": lambda: left * right,
                "div": lambda: left / right,
            }[node[0]]()
        return f"w={previous.text()}"

    if stage == "73.7" and "result" in check:
        a, b, c, d, z = (_gauss(check[key]) for key in "abcdz")
        return f"w={((a * z + b) / (c * z + d)).text()}"

    if stage == "74.1":
        a, b = _q(check["a"]), _q(check["b"])
        state = _q(check["x0"])
        for _ in range(check["replay"]):
            state = a * state + b
        return f"x{check['replay']}={_txt(state)}"

    if stage == "74.2":
        adjacency: dict = {}
        for u, v in check["edges"]:
            adjacency.setdefault(u, set()).add(v)
            adjacency.setdefault(v, set())
            if not check["directed"]:
                adjacency[v].add(u)
        seen = {check["start"]}
        queue = [check["start"]]
        while queue:
            u = queue.pop()
            for w in adjacency.get(u, ()):
                if w not in seen:
                    seen.add(w)
                    queue.append(w)
        return f"reachable={len(seen)}"

    if stage == "74.4":
        adjacency = {}
        for u, v, w in check["edges_w"]:
            adjacency.setdefault(u, []).append((v, w))
            adjacency.setdefault(v, [])
            if not check["directed"]:
                adjacency[v].append((u, w))
        dist = {check["source"]: 0}
        heap = [(0, check["source"])]
        while heap:
            d, u = heapq.heappop(heap)
            if d > dist.get(u, d + 1):
                continue
            for v, w in adjacency.get(u, ()):
                if d + w < dist.get(v, d + w + 1):
                    dist[v] = d + w
                    heapq.heappush(heap, (d + w, v))
        target = max(adjacency)
        return f"d({target})={dist.get(target, 'inf')}"

    if stage == "74.5":  # Kruskal, independent union-find
        edges = sorted(check["edges_w"], key=lambda e: (e[2], str(e[0]), str(e[1])))
        parent: dict = {}

        def find(x):
            parent.setdefault(x, x)
            while parent[x] != x:
                x = parent[x]
            return x

        total = 0
        for u, v, w in edges:
            ru, rv = find(u), find(v)
            if ru != rv:
                parent[ru] = rv
                total += w
        return f"mst={total}"

    if stage == "74.8":
        c1, c2 = _q(check["c1"]), _q(check["c2"])
        return f"x2={_txt(c1 * _q(check['x1']) + c2 * _q(check['x0']))}"

    return None


_RECOMPUTED = (
    "71.2", "71.3", "71.5", "71.8", "71.10", "72.1", "72.5", "72.6", "72.9",
    "72.7", "73.1", "73.2", "73.4", "73.7", "74.1", "74.2", "74.4", "74.5", "74.8",
)


@pytest.mark.parametrize("stage", _RECOMPUTED)
def test_answer_matches_independent_recompute(stage):
    """The stage answer equals an answer recomputed here from the payload inputs."""
    root = int(stage.split(".", 1)[0])
    spec = next(s for s in breadth._specs_for_root(root) if s.stage == stage)
    builder = breadth._DATA_BUILDERS[root]
    generator = GeneratorRegistry.get(spec.registry)
    compared = 0
    for seed in range(DRAWS):
        problem = generator.generate(_rng=random.Random(seed))
        _, answer, data = builder(spec.stage, spec.title, "standard", random.Random(seed))
        assert answer == problem.answer
        expected = _recompute(stage, data["checks"])
        if expected is None:
            continue
        compared += 1
        assert expected == problem.answer, (stage, seed, expected, problem.answer)
    assert compared >= DRAWS // 2, (stage, compared)


@pytest.mark.parametrize("stage", STAGES)
def test_traces_stay_valid(stage):
    root = int(stage.split(".", 1)[0])
    spec = next(s for s in breadth._specs_for_root(root) if s.stage == stage)
    generator = GeneratorRegistry.get(spec.registry)
    for case in ("standard", "edge", "proof_assembly"):
        for seed in range(DRAWS):
            try:
                problem = generator.generate(problem_type=case, _rng=random.Random(seed))
            except ValueError:
                continue
            report = verify_strategy_trace(problem.steps)
            assert report.valid, (stage, case, seed, report.errors)


def test_derivation_lines_do_not_change_answers():
    """Rendering must be answer-neutral: same seeds, renderers off, same answers."""
    reference = {}
    for stage in STAGES:
        root = int(stage.split(".", 1)[0])
        spec = next(s for s in breadth._specs_for_root(root) if s.stage == stage)
        generator = GeneratorRegistry.get(spec.registry)
        reference[stage] = [
            generator.generate(_rng=random.Random(seed)).answer for seed in range(DRAWS)
        ]
    saved = dict(steps._RENDERERS)
    steps._RENDERERS.clear()
    try:
        for stage in STAGES:
            root = int(stage.split(".", 1)[0])
            spec = next(s for s in breadth._specs_for_root(root) if s.stage == stage)
            generator = GeneratorRegistry.get(spec.registry)
            bare = [
                generator.generate(_rng=random.Random(seed)).answer for seed in range(DRAWS)
            ]
            assert bare == reference[stage], stage
    finally:
        steps._RENDERERS.clear()
        steps._RENDERERS.update(saved)


def test_no_stage_emits_a_constant_body():
    """Every c1 stage must vary its derivation across seeds (the original bug)."""
    for stage in STAGES:
        root = int(stage.split(".", 1)[0])
        spec = next(s for s in breadth._specs_for_root(root) if s.stage == stage)
        builder = breadth._DATA_BUILDERS[root]
        bodies = set()
        for seed in range(24):
            _, _, data = builder(spec.stage, spec.title, "standard", random.Random(seed))
            rendered = steps.render_checks(data["checks"])
            assert rendered, (stage, seed)
            bodies.add(rendered)
        assert len(bodies) > 1, stage


# ---------------------------------------------------------------------------
# Regression guards for the 2026-07-25 token-budget fix (72.9/72.10/73.7/73.8)
# ---------------------------------------------------------------------------


def test_answer_not_leaked_into_given_or_question():
    """72.9/72.10/73.7/73.8's ``surface`` used to echo the stage's own answer
    verbatim (e.g. 72.10: ``...min=X, max=Y, t=Z gate=W``, matching
    ``answer: min=X,max=Y`` exactly). ``surface`` lands in BOTH the `given:`
    trace line and the question text (``verified_goal._question`` interpolates
    it straight into the question template), so this was a real answer leak
    in the question itself, not just wasted tokens. Guards against it
    recurring for any of the four fixed stages.
    """
    for stage in ("72.9", "72.10", "73.7", "73.8"):
        root = int(stage.split(".", 1)[0])
        spec = next(s for s in breadth._specs_for_root(root) if s.stage == stage)
        generator = GeneratorRegistry.get(spec.registry)
        checked = 0
        for seed in range(60):
            problem = generator.generate(_rng=random.Random(seed))
            answer = str(problem.answer)
            # Short non-numeric verdicts ("pole") are not the kind of leak this
            # guards against and can legitimately recur in phrasing; only check
            # answers that carry real computed information.
            if not any(ch.isdigit() for ch in answer):
                continue
            checked += 1
            assert answer not in problem.question_template, (stage, seed, answer)
        assert checked > 0, stage  # the digit-bearing branch must be reachable


def test_ivt_bracket_does_not_rederive_shared_endpoint_evals():
    """72.10 (Assembly) used to emit ``eval: f(lo)=...`` and ``eval: f(hi)=...``
    TWICE: once from evt_gate's endpoint sweep, once more from ivt_bracket
    re-deriving the identical two evaluations from scratch immediately after.
    Guards against that duplicate-line regression (verified_goal_steps_c1's
    ``lo_value``/``hi_value`` passthrough).
    """
    generator = GeneratorRegistry.get("verified_goal_72_10")
    checked = 0
    for seed in range(60):
        problem = generator.generate(_rng=random.Random(seed))
        lines = [str(step.content) for step in problem.steps]
        eval_f_lines = [ln for ln in lines if ln.startswith("eval: f(")]
        if not eval_f_lines:
            continue
        checked += 1
        assert len(eval_f_lines) == len(set(eval_f_lines)), (seed, eval_f_lines)
    assert checked > 0


# ---------------------------------------------------------------------------
# Token budget (the 512-token trace ceiling)
# ---------------------------------------------------------------------------
#
# Training tokenizes question+trace and RIGHT-truncates at seq_len=512
# (datasets/synthetic.py). A trace that overruns loses its <|A|> answer region,
# so the stage trains on a malformed target. This gate measures the real
# pipeline (spinner -> formatter -> StarCoder2 + the 17 special tokens) and
# pins each stage to its current worst case over 12 seeds x 3 cases.
#
# BUDGET_CEILING is the design target (400, leaving headroom under 512).
# _OVER_BUDGET records the stages that do not fit today: their question surface
# plus the fixed verified-goal envelope already costs 179-347 tokens before a
# single derivation line, so the derivation cannot be both honest and small
# enough. Two of them (marked HARD, both owned by the c2 band -- not touched
# here) exceed 512 and therefore truncate; that is a curriculum-design
# decision (split the stage or shorten the question surface), not something a
# renderer can fix. The numbers are pinned so the situation cannot silently
# get worse.
#
# 72.9/72.10/73.7/73.8 fixed 2026-07-25 (scripts/audit_token_budget.py):
# 72.10 was 760 (HARD, answer lost on every draw) and 73.8/73.7 were 660/520
# (also HARD). Root causes were (a) the `given:`/question surface echoing the
# stage's own answer verbatim -- verified_goal._question interpolates
# `surface` straight into the question text, so this was a real answer leak,
# not just wasted tokens -- (b) 72.10 re-deriving f(lo)/f(hi) a second time
# for ivt_bracket after evt_gate had already derived them in full, and
# (c) 72.10's cubic instance (up to 4 EVT sample points, a 2-line
# quadratic-formula root solve) where a smaller-degree quadratic instance
# (already one of _evt_72_6's two families) suffices for an Assembly stage
# that combines leaf types rather than re-teaching the polynomial family.
# KNOWN TRADEOFF: 72.10's answer richness dropped from 70 to 35 distinct
# values / 4.2% to 6.2% modal over 800 draws (still far under the 35% modal
# ceiling) as the price of the smaller instance; see
# verified_goal_breadth_c1._assembly_72_10 for the full measurement and the
# richer variant that was rejected for still losing the answer on 11/4000
# draws. Pins below are the observed worst case over 5000 draws each
# (scripts/audit_token_budget.py --samples 5000), rounded up with headroom.
BUDGET_CEILING = 400
HARD_CEILING = 512
_OVER_BUDGET = {
    "74.10": 625,  # HARD: topo+dijkstra, envelope 347 (c2 band, not owned here)
    "74.4": 545,   # HARD: dijkstra, envelope 347 (c2 band, not owned here)
    "72.10": 520,  # was HARD:760 -- fixed 2026-07-25, worst observed 511/5000
    "73.8": 495,   # was HARD:660 -- fixed 2026-07-25, worst observed 483/5000
    "73.7": 470,   # was HARD:520 -- fixed 2026-07-25, worst observed 461/5000
    "73.1": 480,
    "72.6": 480,
    "72.9": 460,   # was 480 -- fixed 2026-07-25, worst observed 448/5000
    "72.1": 475,
    "71.2": 450,
    "73.3": 425,
    "74.1": 425,
    "74.5": 420,
    "73.4": 420,
    # 74.6/74.7 re-pinned 2026-09-02: the edit/lcs tables render one term per
    # cell (characters compared, verdict, operands, result) instead of a bare
    # row vector, at ~10-13 tokens per cell. Instance capped at 16 (edit) / 12
    # (lcs) cells to fit. Worst observed 502 / 464 over 3000 draws
    # (scripts/audit_token_budget.py); 74.6 sits at the hard ceiling the way
    # 80.8 does in test_token_budget_repair. See
    # .agents/notes/implemented/bug-fix/2026-09-02-stage-74-6-dp-cells.md.
    "74.6": HARD_CEILING,
    "74.7": 480,
}


@pytest.mark.slow
def test_worst_case_token_budget():
    transformers = pytest.importorskip("transformers")
    from olympiad_data.core.formatter import ProblemFormatter
    from olympiad_data.language import PHRASE_BANKS, WordSpinner

    try:
        tokenizer = transformers.AutoTokenizer.from_pretrained("bigcode/starcoder2-15b")
    except Exception as exc:  # offline / no cache: the gate cannot run
        pytest.skip(f"tokenizer unavailable: {exc}")
    formatter = ProblemFormatter()
    tokenizer.add_special_tokens(
        {"additional_special_tokens": formatter.get_special_tokens_list()}
    )
    spinner = WordSpinner(PHRASE_BANKS, seed=0)

    offenders = []
    for stage in STAGES:
        root = int(stage.split(".", 1)[0])
        spec = next(s for s in breadth._specs_for_root(root) if s.stage == stage)
        generator = GeneratorRegistry.get(spec.registry)
        worst = 0
        for case in ("standard", "edge", "proof_assembly"):
            for seed in range(12):
                try:
                    problem = generator.generate(problem_type=case, _rng=random.Random(seed))
                except ValueError:
                    continue
                text = formatter.format(spinner.spin_problem(problem)).text
                worst = max(worst, len(tokenizer.encode(text)) + 1)
        ceiling = _OVER_BUDGET.get(stage, BUDGET_CEILING)
        if worst > ceiling:
            offenders.append((stage, worst, ceiling))
    assert not offenders, offenders
