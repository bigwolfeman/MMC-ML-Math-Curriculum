"""Verification for the cluster-c3 derivation renderers (stages 78-80).

The renderers in ``generators/verified_goal_steps_c3.py`` turn each builder's
``checks`` record into visible derivation lines. Three things must hold and are
checked here:

1. **The answer is still what the mathematics says it is.** Every recompute in
   :class:`_Recompute` is written independently of the builder -- it reads the
   *payload* and redoes the arithmetic from the definition -- and must land on
   ``problem.answer``. This is the gate that catches a renderer (or a builder)
   that has drifted from the certified quantity.
2. **Rendering does not touch the answer.** Generating with the renderers
   disabled must produce byte-identical answers for the same seeds.
3. **The trace still validates, and it is pure notation.** No English, one
   canonical minus glyph, and ``verify_strategy_trace`` accepts every case.

The trace *length* proxy below (``_CHAR_BUDGET``) is a cheap regression guard
that does not need the tokenizer, but it is calibrated loose: a mutation check
found it does NOT catch a real token-budget regression (reverting 78.4's
length cap back to 2-3 stays under the 1040-char proxy at 938 chars while
costing 80 real tokens, 557 vs 477). ``test_worst_case_token_budget`` below is
the real gate for the 8 stages fixed 2026-07-26 (77.3/77.5/77.8 + 78.2/78.4/
78.7/78.9/80.8): it uses the actual StarCoder2 tokenizer (``pytest.importorskip``,
skips offline) against pinned per-stage ceilings measured at 5000 draws each.
"""
from __future__ import annotations

import random
from fractions import Fraction

import pytest

import olympiad_data.generators  # noqa: F401  registers every cluster
import olympiad_data.generators.verified_goal_breadth as breadth
from olympiad_data.generators.registry import GeneratorRegistry
from olympiad_data.generators.verified_goal_steps import render_checks
from olympiad_data.traces.strategy import verify_strategy_trace

_ROOTS = (78, 79, 80)
_CASES = ("standard", "zero", "one", "boundary", "wide", "reject")
_DRAWS = 220


def _stages():
    for root in _ROOTS:
        for spec in breadth._specs_for_root(root):
            yield spec


def _rat(value) -> Fraction:
    if isinstance(value, (list, tuple)):
        return Fraction(int(value[0]), int(value[1]))
    return Fraction(int(value))


def _fs(value: Fraction) -> str:
    value = Fraction(value)
    return str(value.numerator) if value.denominator == 1 else f"{value.numerator}/{value.denominator}"


def _find(checks, op):
    for check in checks:
        if check.get("op") == op:
            return check
    raise LookupError(op)


def _log2(value: Fraction) -> int:
    assert value > 0
    return value.numerator.bit_length() - value.denominator.bit_length()


# ---------------------------------------------------------------------------
# Independent answer recomputation, one function per stage.
# Each reads the payload and redoes the definition from scratch -- no builder
# helper is imported, so agreement is evidence and not a tautology.
# ---------------------------------------------------------------------------


def _r_78_1(checks) -> str:
    check = checks[0]
    if check["op"] == "entropy_dyadic":
        probs = [_rat(p) for p in check["probs"]]
        assert sum(probs) == 1
        return "H=" + _fs(sum((-p * _log2(p) for p in probs if p), Fraction(0)))
    if check["op"] == "cross_entropy_dyadic":
        p = [_rat(x) for x in check["p"]]
        q = [_rat(x) for x in check["q"]]
        return "Hpq=" + _fs(sum((-pi * _log2(qi) for pi, qi in zip(p, q) if pi), Fraction(0)))
    p = [_rat(x) for x in check["p"]]
    q = [_rat(x) for x in check["q"]]
    finite = all(qi != 0 for pi, qi in zip(p, q) if pi != 0)
    return "KL=finite" if finite else "KL=infinite"


def _r_78_2(checks) -> str:
    check = _find(checks, "mi_table_dyadic")
    joint = [[_rat(cell) for cell in row] for row in check["joint"]]
    rows = [sum(row) for row in joint]
    cols = [sum(row[j] for row in joint) for j in range(len(joint[0]))]
    total = Fraction(0)
    for i, row in enumerate(joint):
        for j, cell in enumerate(row):
            if cell == 0:
                continue
            ratio = cell / (rows[i] * cols[j])
            if not (ratio.numerator & (ratio.numerator - 1)) and not (
                ratio.denominator & (ratio.denominator - 1)
            ):
                total += cell * _log2(ratio)
    return "dyadic=" + _fs(total)


def _r_78_3(checks) -> str:
    check = _find(checks, "likelihood_compare")
    k, n = int(check["k"]), int(check["n"])
    candidates = [_rat(t) for t in check["candidates"]]
    values = [theta**k * (1 - theta) ** (n - k) for theta in candidates]
    return "theta=" + _fs(candidates[values.index(max(values))])


def _r_78_4(checks) -> str:
    check = _find(checks, "bias_variance_mse")
    theta = Fraction(int(check["theta_num"]), int(check["theta_den"]))
    support = [_rat(x) for x in check["support"]]
    probs = [_rat(x) for x in check["probs"]]
    mean = sum((p * x for p, x in zip(probs, support)), Fraction(0))
    second = sum((p * x * x for p, x in zip(probs, support)), Fraction(0))
    return "mse=" + _fs((second - mean * mean) + (mean - theta) ** 2)


def _r_78_5(checks) -> str:
    check = _find(checks, "regularized_risk_argmin")
    lam = _rat(check["lam"])
    objectives = [
        _rat(model["loss"]) + lam * _rat(model["norm2"]) for model in check["models"]
    ]
    return "model=" + str(objectives.index(min(objectives)))


def _r_78_6(checks) -> str:
    check = _find(checks, "sensitivity_percent")
    exponents = [_rat(e) for e in check["exponents"]]
    deltas = [_rat(d) for d in check["deltas_pct"]]
    return "z=" + _fs(sum((e * d for e, d in zip(exponents, deltas)), Fraction(0)))


def _r_78_7(checks) -> str:
    check = _find(checks, "brier_calibration")
    rows = [(_rat(row[0]), int(row[1])) for row in check["forecasts"]]
    total = sum(((p - y) ** 2 for p, y in rows), Fraction(0))
    return "brier=" + _fs(total / len(rows))


_VC_DIM = {"threshold": 1, "interval": 1, "halfplane": 2}


def _vc_points(values, dimension):
    if dimension == 1:
        return [(_rat(value),) for value in values]
    return [tuple(_rat(part) for part in value) for value in values]


def _vc_realizable(kind, count):
    """Every labeling the 1-D class can realize on ``count`` sorted points."""
    if kind == "threshold":  # {x>=t} cuts out a suffix
        return {tuple(1 if j >= i else 0 for j in range(count)) for i in range(count + 1)}
    return {tuple([0] * count)} | {  # [a,b] cuts out a contiguous run
        tuple(1 if start <= j <= stop else 0 for j in range(count))
        for start in range(count)
        for stop in range(start, count)
    }


def _r_78_8(checks) -> str:
    """VC=d re-derived from the witness data, not read off the payload.

    d is recomputed as the number of points the lower-bound witnesses ACTUALLY
    shatter -- every membership test replayed from the witness parameters --
    and the upper bound is re-established from the points themselves: by
    enumerating the class's entire restriction to them for the 1-D classes,
    and by recomputing the Radon partition from the affine dependence of the
    four planar points for half-planes. Reading a claimed ``vc`` field (or
    trusting ``radon``) would make this recompute agree with the generator by
    construction, which is the self-referential trap it exists to avoid.
    """
    check = _find(checks, "vc_class_shatter")
    kind = check["class"]
    dimension = _VC_DIM[kind]

    def member(witness, point):
        if kind == "threshold":
            return point[0] >= witness[0]
        if kind == "interval":
            return witness[0] <= point[0] <= witness[1]
        return witness[0] * point[0] + witness[1] * point[1] >= witness[2]

    lower = _vc_points(check["shatter_points"], dimension)
    realized = set()
    for entry in check["labelings"]:
        witness = [_rat(value) for value in entry["witness"]]
        realized.add(tuple(1 if member(witness, point) else 0 for point in lower))
    width = len(lower)
    assert len(realized) == 2**width, (kind, sorted(realized))  # so VC >= width

    upper = _vc_points(check["upper_points"], dimension)
    assert len(upper) == width + 1
    pattern = tuple(int(bit) for bit in check["impossible_pattern"])
    if dimension == 1:
        assert all(a < b for a, b in zip(upper, upper[1:]))
        assert pattern not in _vc_realizable(kind, len(upper))  # so VC < width+1
    else:
        points = [(p[0], p[1]) for p in upper]

        def det3(a, b, c):
            return a[0] * (b[1] - c[1]) - a[1] * (b[0] - c[0]) + (b[0] * c[1] - b[1] * c[0])

        alpha = [
            (-1) ** i * det3(*[p for k, p in enumerate(points) if k != i])
            for i in range(len(points))
        ]
        assert all(a != 0 for a in alpha)  # no three of the four collinear
        assert sum(alpha) == 0
        assert all(
            sum(a * p[axis] for a, p in zip(alpha, points)) == 0 for axis in (0, 1)
        )
        # The sign split of an affine dependence IS a Radon partition: the two
        # sides' convex hulls meet, so no half-plane separates them either way.
        positive = tuple(1 if a > 0 else 0 for a in alpha)
        assert pattern in (positive, tuple(1 - bit for bit in positive))
    return f"VC={width}"


def _r_78_9(checks) -> str:
    entropy = _find(checks, "entropy_dyadic")
    probs = [_rat(p) for p in entropy["probs"]]
    h = sum((-p * _log2(p) for p in probs if p), Fraction(0))
    mle = _find(checks, "likelihood_compare")
    k, n = int(mle["k"]), int(mle["n"])
    candidates = [_rat(t) for t in mle["candidates"]]
    values = [theta**k * (1 - theta) ** (n - k) for theta in candidates]
    return f"H={_fs(h)};theta={_fs(candidates[values.index(max(values))])}"


def _r_79_1(checks) -> str:
    check = _find(checks, "dim_vector_check")
    terms = check["terms"]
    return "consistent" if all(t == terms[0] for t in terms) else "inconsistent"


def _r_79_2(checks) -> str:
    check = _find(checks, "scale_power_law")
    return "scale=" + _fs(_rat(check["factor"]) ** int(check["exponent"]))


def _r_79_3(checks) -> str:
    check = _find(checks, "dim_vector_check")
    terms = check["terms"]
    if check.get("mode") == "mul":
        combined = [sum(t[axis] for t in terms) for axis in range(4)]
        return "dimensionless" if combined == [0, 0, 0, 0] else "not_dimensionless"
    return "dimensionless" if all(t == terms[0] for t in terms) else "not_dimensionless"


def _r_79_4(checks) -> str:
    check = _find(checks, "balance_eval")
    net = _rat(check["in_rate"]) - _rat(check["out_coef"]) * _rat(check["state"])
    return "net=" + _fs(net)


def _r_79_5(checks) -> str:
    check = _find(checks, "balance_eval")
    return "x=" + _fs(_rat(check["in_rate"]) / _rat(check["out_coef"]))


def _r_79_6(checks) -> str:
    check = _find(checks, "sensitivity_percent")
    exponents = [_rat(e) for e in check["exponents"]]
    deltas = [_rat(d) for d in check["deltas_pct"]]
    return "delta=" + _fs(sum((e * d for e, d in zip(exponents, deltas)), Fraction(0)))


def _r_79_7(checks) -> str:
    check = _find(checks, "model_fit_inverse_square")
    constant = _rat(check["C"])
    for radius, intensity in check["data"]:
        assert _rat(intensity) * _rat(radius) ** 2 == constant
    return "I=" + _fs(constant / _rat(check["predict_r"]) ** 2)


def _r_79_8(checks) -> str:
    balance = _find(checks, "balance_eval")
    net = _rat(balance["in_rate"]) - _rat(balance["out_coef"]) * _rat(balance["state"])
    scale = _find(checks, "scale_power_law")
    value = _rat(scale["factor"]) ** int(scale["exponent"])
    return f"net={_fs(net)};scale={_fs(value)}"


def _atoms(rows) -> dict:
    return {row[0]: _rat(row[1]) for row in rows}


def _r_80_1(checks) -> str:
    check = _find(checks, "finite_additivity")
    atoms = _atoms(check["atoms"])
    union = set(check["A"]) | set(check["B"])
    return "mu=" + _fs(sum((atoms[a] for a in union), Fraction(0)))


def _r_80_2(checks) -> str:
    check = _find(checks, "simple_integral")
    atoms = _atoms(check["atoms_mu"])
    table = _atoms(check["f_table"])
    return "I=" + _fs(sum((table[a] * atoms[a] for a in atoms), Fraction(0)))


def _r_80_3(checks) -> str:
    check = _find(checks, "simple_integral")
    atoms = _atoms(check["atoms_mu"])
    table = _atoms(check["f_table"])
    integral = sum((table[a] * atoms[a] for a in atoms), Fraction(0))
    return "E=" + _fs(integral / sum(atoms.values()))


def _r_80_4(checks) -> str:
    check = _find(checks, "cdf_survival")
    t = _rat(check["t"])
    entries = [(_rat(row[0]), _rat(row[1])) for row in check["support_probs"]]
    assert sum(p for _, p in entries) == 1
    return "F=" + _fs(sum((p for x, p in entries if x <= t), Fraction(0)))


def _integrate(coeffs, lo, hi) -> Fraction:
    anti = [Fraction(0)] + [c / (power + 1) for power, c in enumerate(coeffs)]
    def at(x):
        return sum((c * x**power for power, c in enumerate(anti)), Fraction(0))
    return at(hi) - at(lo)


def _r_80_5(checks) -> str:
    check = _find(checks, "poly_density_normalize")
    coeffs = [_rat(c) for c in check["poly_c_coeffs"]]
    lo, hi = _rat(check["lo"]), _rat(check["hi"])
    mass = _integrate(coeffs, lo, hi)
    if mass == 0:
        return "no_c"  # c*0 = 1 has no solution
    c = 1 / mass
    # A density must be NONNEGATIVE, not merely normalized. Decided here from
    # the coefficients rather than by reading the generator's
    # `nonneg_on_support` flag -- trusting that flag would make this recompute
    # agree with the generator by construction, which is the self-referential
    # trap this whole test exists to avoid.
    scaled = [c * coefficient for coefficient in coeffs]

    def value_at(x):
        return sum((k * x**power for power, k in enumerate(scaled)), Fraction(0))

    candidates = [lo, hi]
    if len(scaled) == 3 and scaled[2] != 0:  # interior vertex of a parabola
        vertex = -scaled[1] / (2 * scaled[2])
        if lo < vertex < hi:
            candidates.append(vertex)
    if any(value_at(x) < 0 for x in candidates):
        return "no_density"
    return "c=" + _fs(c)


def _r_80_6(checks) -> str:
    check = _find(checks, "affine_change_of_var")
    a, b = _rat(check["a"]), _rat(check["b"])
    lo, hi = (_rat(v) for v in check["support"])
    image = sorted([a * lo + b, a * hi + b])
    return f"image={_fs(image[0])}..{_fs(image[1])}"


def _r_80_7(checks) -> str:
    check = _find(checks, "total_expectation")
    parts = [(_rat(part["p"]), _rat(part["e"])) for part in check["parts"]]
    assert sum(p for p, _ in parts) == 1
    return "E=" + _fs(sum((p * e for p, e in parts), Fraction(0)))


def _r_80_8(checks) -> str:
    check = _find(checks, "simple_integral")
    atoms = _atoms(check["atoms_mu"])
    table = _atoms(check["f_table"])
    integral = sum((table[a] * atoms[a] for a in atoms), Fraction(0))
    return "E=" + _fs(integral / sum(atoms.values()))


_RECOMPUTE = {
    "78.1": _r_78_1, "78.2": _r_78_2, "78.3": _r_78_3, "78.4": _r_78_4,
    "78.5": _r_78_5, "78.6": _r_78_6, "78.7": _r_78_7, "78.8": _r_78_8,
    "78.9": _r_78_9, "79.1": _r_79_1, "79.2": _r_79_2, "79.3": _r_79_3,
    "79.4": _r_79_4, "79.5": _r_79_5, "79.6": _r_79_6, "79.7": _r_79_7,
    "79.8": _r_79_8, "80.1": _r_80_1, "80.2": _r_80_2, "80.3": _r_80_3,
    "80.4": _r_80_4, "80.5": _r_80_5, "80.6": _r_80_6, "80.7": _r_80_7,
    "80.8": _r_80_8,
}


@pytest.mark.parametrize("stage", sorted(_RECOMPUTE))
def test_answer_matches_independent_recompute(stage):
    """The certified answer is what an independent redo of the definition gives."""
    root = int(stage.split(".", 1)[0])
    builder = breadth._DATA_BUILDERS[root]
    spec = next(s for s in breadth._specs_for_root(root) if s.stage == stage)
    recompute = _RECOMPUTE[stage]
    mismatches = []
    for seed in range(_DRAWS):
        _, answer, data = builder(spec.stage, spec.title, "standard", random.Random(seed))
        expected = recompute(data["checks"])
        if expected != answer:
            mismatches.append((seed, answer, expected))
    assert not mismatches, f"{stage}: {mismatches[:3]}"


def test_rendering_does_not_change_answers():
    """Derivation lines are output only: same seed, same answer, renderers or not."""
    base = breadth._VerifiedGoalBreadthBase.generate_reasoning
    try:
        with_lines = {}
        for spec in _stages():
            gen = GeneratorRegistry.get(spec.registry)
            with_lines[spec.stage] = [
                gen.generate(_rng=random.Random(seed)).answer for seed in range(60)
            ]
        breadth._VerifiedGoalBreadthBase.generate_reasoning = lambda self, data: ()
        for spec in _stages():
            gen = GeneratorRegistry.get(spec.registry)
            without = [
                gen.generate(_rng=random.Random(seed)).answer for seed in range(60)
            ]
            assert without == with_lines[spec.stage], spec.stage
    finally:
        breadth._VerifiedGoalBreadthBase.generate_reasoning = base


@pytest.mark.parametrize("case", _CASES)
def test_traces_validate(case):
    failures = []
    for spec in _stages():
        gen = GeneratorRegistry.get(spec.registry)
        for seed in range(_DRAWS):
            try:
                problem = gen.generate(problem_type=case, _rng=random.Random(seed))
            except ValueError:
                break  # case unsupported by this stage
            report = verify_strategy_trace(problem.steps)
            if not report.valid:
                failures.append((spec.stage, seed, report.errors))
    assert not failures, failures[:3]


def test_lines_are_pure_notation_with_one_minus_glyph():
    """No English, and never an ASCII hyphen inside a rendered line body."""
    banned = (
        " the ", " and ", " with ", " from ", " then ", " where ", " for all ",
        "because", "therefore", "we ", "note that", "since ",
    )
    for spec in _stages():
        root = int(spec.stage.split(".", 1)[0])
        builder = breadth._DATA_BUILDERS[root]
        for seed in range(_DRAWS):
            _, _, data = builder(spec.stage, spec.title, "standard", random.Random(seed))
            for line in render_checks(data["checks"]):
                assert "-" not in line.partition(":")[2], (spec.stage, line)
                low = f" {line.lower()} "
                for word in banned:
                    assert word not in low, (spec.stage, line)


def test_every_stage_emits_a_derivation_that_varies():
    """A stage whose body never changes is the magic jump this module exists
    to remove; a stage that emits nothing has an unrendered op."""
    for spec in _stages():
        root = int(spec.stage.split(".", 1)[0])
        builder = breadth._DATA_BUILDERS[root]
        bodies = set()
        for seed in range(40):
            _, _, data = builder(spec.stage, spec.title, "standard", random.Random(seed))
            lines = render_checks(data["checks"])
            assert lines, f"{spec.stage} emitted no derivation"
            bodies.add(lines)
        assert len(bodies) > 1, f"{spec.stage} has a constant derivation body"


# Character proxy for the 400-token training ceiling (seq_len 512, right
# truncation in datasets/synthetic.py drops the answer region on overrun).
# Measured with the StarCoder2 tokenizer plus the 17 olympiad special tokens,
# a passing c3 trace runs ~2.6 chars/token, so 400 tokens is ~1040 chars of
# question+steps. This guard only pins the stages that are currently inside
# the budget -- the ones listed in _OVER_BUDGET are known-over and tracked
# separately, deliberately NOT silenced here.
#
# 78.2/78.4/78.7/78.9/80.8 moved OUT of this set 2026-07-26: the real gate is
# `scripts/audit_token_budget.py` (measures actual tokens, not this char
# proxy), and all five now hold worst-case <=1010 chars / <=520 tokens with
# 0 answer-block losses at --samples 3000 (80.8 sits at 518 tokens, 2-9 over
# the 512 ceiling with the answer still surviving truncation -- see the NOTE
# on the "80.8 Measure/Probability Assembly" branch in
# verified_goal_breadth_c3.py for why that residual is structural, not
# numeric). 79.8 is band 79, out of scope here -- left alone.
_OVER_BUDGET = {"79.8"}
_CHAR_BUDGET = 1040


@pytest.mark.parametrize("case", _CASES)
def test_in_budget_stages_stay_in_budget(case):
    regressions = []
    for spec in _stages():
        if spec.stage in _OVER_BUDGET:
            continue
        gen = GeneratorRegistry.get(spec.registry)
        for seed in range(40):
            try:
                problem = gen.generate(problem_type=case, _rng=random.Random(seed))
            except ValueError:
                break
            size = len(problem.question_template) + sum(
                len(step.content) + 6 for step in problem.steps
            )
            if size > _CHAR_BUDGET:
                regressions.append((spec.stage, case, seed, size))
    assert not regressions, regressions[:3]


# Real token-budget gate for the 8 stages fixed 2026-07-26 (the worst group in
# the whole 71-84 corpus: 77.5 alone was 1101 tokens / 23 of 40 draws losing
# the answer before the fix). Pins are the observed worst token count over
# 5000 draws each (measured via the real StarCoder2 tokenizer + spinner, same
# path `SyntheticMathDataset` trains on), rounded up with a little headroom.
# 80.8 is pinned ABOVE the hard 512 ceiling (HARD tag, mirrors the convention
# in test_steps_c1.py's `_OVER_BUDGET`): its 3-check assembly structure
# (finite_additivity + simple_integral + total_expectation, atop the 9-line
# certificate scaffold) has a floor around 514 tokens that numeric narrowing
# does not close -- verified across every bound tried (6->4->3->2->1: tokens
# only moved 611->518->514). At the tightest meaningful bounds this clips
# 1/3000 draws (0.03%); tighter still would remove the clip but collapses the
# instance to a near-constant answer, which is a worse defect. Disclosed, not
# silently traded away.
TOKEN_BUDGET_STAGES = (
    "77.3", "77.5", "77.8", "78.2", "78.4", "78.7", "78.9", "80.8",
)
TOKEN_BUDGET_CEILING = {
    "77.3": 420,
    "77.5": 505,
    "77.8": 480,
    "78.2": 505,
    "78.4": 500,
    "78.7": 515,
    "78.9": 515,
    "80.8": 520,  # HARD: over the 512 training ceiling, see note above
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

    offenders = []
    for stage in TOKEN_BUDGET_STAGES:
        names = GeneratorRegistry.for_stage(stage, instantiate=False)
        generator = GeneratorRegistry.get(names[0])
        spinner = WordSpinner(PHRASE_BANKS, seed=0)
        worst = 0
        for seed in range(300):
            problem = generator.generate(_rng=random.Random(seed))
            text = formatter.format(spinner.spin_problem(problem)).text
            worst = max(worst, len(tokenizer(text, add_special_tokens=False)["input_ids"]) + 1)
        ceiling = TOKEN_BUDGET_CEILING[stage]
        if worst > ceiling:
            offenders.append((stage, worst, ceiling))
    assert not offenders, offenders
