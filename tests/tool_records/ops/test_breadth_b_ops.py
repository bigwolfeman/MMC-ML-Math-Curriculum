"""W-VB76: the Python ops of `ops/breadth_b.py` (bands 77-79, the verified_goal breadth siblings).

- Parity: every emitter of every op prints the same text as the op's reference (another route: a term-by-term
  Fraction sum, a support test, a per-dimension comparison), on `OPS_PARITY_N` seeded questions (default 60; the gate
  runs 1,000); every emitter applies to some input; the generator varies its inputs.
- Shapes: each op writes at least as many program shapes (`api_surface.program_shape`) as it has emitters.
- Real draws: each Python lane block of `band-76-79-breadth/` compiles the draws of seeds 1-400 it keeps into
  programs that admission's own judge accepts, every variant. A tuple column that mixes an integer and a fraction
  (78.15 145/400 draws, 79.15 319/400) compiles since W-API2's `compile._unify` (3f2124b): a test pins it.
- Each reference agrees with a value worked by hand (N-54).
- Each refusal is named: a quadrature interval the prose does not state, a relative error at f(x) = 0, a
  likelihood tie, a p or q that is not a distribution, an MSE whose P does not sum to 1, a tie of two models,
  vectors of two lengths, an outcome outside {0,1}, data off one inverse-square law.
- Falsification: an emitter with a real mistake (the trapezoid rule without the halved end points; the Brier score
  without the square) fails parity, and a wrong reference (the KL verdict over q's support instead of p's) fails
  parity.
"""
from __future__ import annotations

import os
import random
from fractions import Fraction
from pathlib import Path

import pytest

from olympiad_data.tool_records import admission as A
from olympiad_data.tool_records import api_surface as API
from olympiad_data.tool_records import family as F
from olympiad_data.tool_records import lane_spec as LS
from olympiad_data.tool_records.ops import breadth_b as BB
from olympiad_data.tool_records.ops import compile as OC
from olympiad_data.tool_records.ops import registry as R
from olympiad_data.tool_records.ops import transcribe as TR
from olympiad_data.tool_records.pyexec import PyExecutor

from op_draws import judge_every_variant, op_lane
from test_parity import diversity_bar, parity_failures, parity_run

N_INPUTS = int(os.environ.get("OPS_PARITY_N", "60"))
TRACES = Path(__file__).resolve().parents[3] / "docs/specs/02-track-b-curriculum-and-rl/traces"
FILES = [TRACES / "band-76-79-breadth/verified-goal-breadth.md"]
MINE = sorted(op.name for op in R.all_ops() if op.module == "breadth_b")
_KL = ("ff_ff", "ff_ii", "fff_fff", "fff_ffi", "fff_fif", "fff_iff", "ffff_ffff", "ffff_fffi", "ffff_ffif",
       "ffff_fiff", "ffff_ifff")


@pytest.fixture(scope="module")
def ex():
    with PyExecutor(2) as x:
        yield x


@pytest.fixture(scope="module")
def drawer():
    from olympiad_data.tool_records.draw import Drawer

    return Drawer(1.0)


@pytest.fixture(scope="module")
def fam():
    return F.load_family(FILES)


def _args(question: str, op_line: str) -> list:
    decl = op_lane("x.1", "t", f"op: {op_line}").declarations()
    atoms = TR.transcribe(question, **decl)
    return [R.Arg(OC.atom_type(atoms.ref(r)), None, atoms.ref(r), None) for r in LS.parse_op_line(op_line).refs()]


def reference(op_name: str, question: str, op_line: str) -> str:
    """The op's reference oracle on a question, through the transcriber (the path parity takes)."""
    return R.lookup(op_name).reference(*_args(question, op_line))


def test_the_module_registers_its_ops():
    want = (["b77_midpoint_rule"] + [f"b77_relative_error_{s}" for s in ("fff", "ffi", "iff", "ifi")]
            + ["b77_trapezoid_rule", "b78_brier_score"] + [f"b78_kl_finite_{s}" for s in _KL]
            + ["b78_mle_index", "b78_mse_f", "b78_mse_i", "b78_penalized_argmin_f", "b78_penalized_argmin_i",
               "b78_preactivation", "b79_inverse_square_predict", "b79_power_ratio_f", "b79_power_ratio_i",
               "b79_product_dimensionless", "b79_sensitivity"]
            + [f"b79_spring_extension_{s}" for s in ("ff", "fi", "if", "ii")] + ["b79_sum_dimensionless"]
            + [f"b79_tank_rate_{s}" for s in ("ffi", "fii", "ifi", "iii")])
    assert MINE == sorted(want)
    # r_in − c·S with three integers has one honest shape (the Fraction of an int is the int: N-35)
    for name in MINE:
        assert len(R.lookup(name).python_emitters) == (1 if name == "b79_tank_rate_iii" else 2), name


@pytest.mark.parametrize("name", MINE)
def test_every_emitter_prints_the_same_and_the_reference(ex, name):
    op = R.lookup(name)
    failures, seen, _, n_questions = parity_run(op, ex, N_INPUTS)
    assert failures == [], failures[:3]
    assert max(seen) == len(op.python_emitters), seen  # every emitter applied to some input
    assert n_questions >= diversity_bar(op, N_INPUTS), n_questions


@pytest.mark.parametrize("name", MINE)
def test_each_emitter_writes_its_own_program_shape(name):
    op = R.lookup(name)
    rng = random.Random(f"{name}|shapes")
    shapes = set()
    for _ in range(20):
        c = R.case(op.parity(rng))
        lane = op_lane("x.1", "parity", f"op: {c.op_line}")
        for comp in OC.fill_variants(lane, c.question):
            shapes.add(API.program_shape(comp.filled.body))
    assert len(shapes) >= len(op.python_emitters), shapes


PY_STAGES = ["77.9", "77.12", "78.11", "78.13", "78.14", "78.15", "78.16", "78.17", "79.10", "79.11", "79.12", "79.13",
             "79.14", "79.15"]

def test_the_python_blocks_are_the_ones_this_file_judges(fam):
    assert sorted((s for (s, _), by in fam.blocks.items() if "python" in by), key=lambda s: tuple(map(int, s.split(".")))) \
        == PY_STAGES


@pytest.mark.parametrize("stage", PY_STAGES)
def test_the_python_block_admits_its_real_draws(ex, drawer, fam, stage):
    """The first 30 kept draws of seeds 1-400 admit, every variant."""
    ((_, lane),) = [k for k in fam.blocks if k[0] == stage]
    block = fam.blocks[(stage, lane)]["python"]
    seeds = []
    for seed in range(1, 401):
        d = drawer.draw_lane(stage, lane, seed)
        if d is None or A.predicate_hit(block, d) is not None:
            continue
        seeds.append(seed)
        if len(seeds) == 30:
            break
    assert len(seeds) == 30, seeds
    judged = judge_every_variant(drawer, ex, block, stage, lane, seeds)
    bad = [(j.seed, j.question, [v[1:] for v in j.variants if v[1] is not None]) for j in judged if not j.admitted]
    assert bad == [], bad[:3]


@pytest.mark.parametrize("op_name,question,op_line,want", [
    # h = 1/2, midpoints −3/4 and −1/4: (5/2 + 3/2) · 1/2 = 2
    ("b77_midpoint_rule", "Let f(x)=1-2x on [−1,0]. Use the midpoint rule with n=2 subintervals to find ∫f dx.",
     "b77_midpoint_rule(e1, n3, n4, n5)", "2"),
    # h = 2: (f(−1) + f(1)) / 2 · 2 = (2 + 0) / 2 · 2 = 2
    ("b77_trapezoid_rule", "Let f(x)=1-x on [−1,1]. Use the trapezoid rule with n=1 subintervals to find ∫f dx.",
     "b77_trapezoid_rule(e1, n2, n3, n4)", "2"),
    # 5 · 1/50 / 2 = 1/20
    ("b77_relative_error_ifi", "Let f satisfy f'(x)=−5 and |Δx|≤1/50 near x, with |Δy|≤|f'(x)|·|Δx| by the "
     "first-order bound. Given f(x)=−2, decide whether the relative error ρ=|Δy|/|f(x)| is defined. If defined, give "
     "ρ; if not, give rel_undefined.", "b77_relative_error_ifi(n1, n2, n3, n4)", "1/20"),
    # 9/2 · 1/100 / 4 = 9/800
    ("b77_relative_error_ffi", "Let f satisfy f'(x)=−9/2 and |Δx|≤1/100 near x, with |Δy|≤|f'(x)|·|Δx| by the "
     "first-order bound. Given f(x)=−4, decide whether the relative error ρ=|Δy|/|f(x)| is defined. If defined, give "
     "ρ; if not, give rel_undefined.", "b77_relative_error_ffi(n1, n2, n3, n4, n5)", "9/800"),
    # p₁ = 1/2 > 0 where q₁ = 0
    ("b78_kl_finite_ff_ii", "Let p have p₀=1/2, p₁=1/2 and q have q₀=1, q₁=0 (probability distributions). Decide "
     "whether the KL divergence D(p‖q)=Σp_i·log₂(p_i/q_i) is finite. Answer finite or infinite.",
     "b78_kl_finite_ff_ii(n1, n2, n3, n4, n5, n6)", "infinite"),
    ("b78_kl_finite_ff_ff", "Let p have p₀=4/9, p₁=5/9 and q have q₀=1/2, q₁=1/2 (probability distributions). Decide "
     "whether the KL divergence D(p‖q)=Σp_i·log₂(p_i/q_i) is finite. Answer finite or infinite.",
     "b78_kl_finite_ff_ff(n1, n2, n3, n4, n5, n6, n7, n8)", "finite"),
    # k = n = 6: θ⁶ grows with θ, so the last candidate 4/5
    ("b78_mle_index", "A coin shows k=6 heads in n=6 tosses. Candidates 0..3 are θ∈[1/5,2/5,3/5,4/5] in order. Find "
     "the index of the θ that maximises the likelihood L(θ)=θ^k(1−θ)^(n−k).", "b78_mle_index(n1, n2, n3, d1, n12)", "3"),
    # 4 · 1/3 + 1 · 2/3 = 2
    ("b78_mse_i", "An estimator T targets θ=1 and takes value x with probability P(x) over the pairs (x,P): (−1,1/3), "
     "(2,2/3). Find its mean squared error MSE=E[(T−θ)²].", "b78_mse_i(n1, d1, n5, n6, n7)", "2"),
    # (11/2)² · 1/3 + (15/2)² · 2/3 = 121/12 + 450/12 = 571/12
    ("b78_mse_f", "An estimator T targets θ=1/2 and takes value x with probability P(x) over the pairs (x,P): (6,1/3), "
     "(8,2/3). Find its mean squared error MSE=E[(T−θ)²].", "b78_mse_f(n1, n2, d1, n6, n7, n8)", "571/12"),
    # 4 + 7/4 = 23/4 < 7 + 6/4 = 17/2
    ("b78_penalized_argmin_f", "Models 0..1 have (loss,‖w‖²)=[(4,7), (7,6)]. With λ=1/4, find the index of the model "
     "minimising J=loss+λ·‖w‖².", "b78_penalized_argmin_f(n1, d1, n6, n7)", "0"),
    # 5 + 4 = 9 > 2 + 3 = 5
    ("b78_penalized_argmin_i", "Models 0..1 have (loss,‖w‖²)=[(5,4), (2,3)]. With λ=1, find the index of the model "
     "minimising J=loss+λ·‖w‖².", "b78_penalized_argmin_i(n1, d1, n6)", "1"),
    # 9 + 4 + 2
    ("b78_preactivation", "Let w=[−3,1], x=[−3,4], b=2. Find the pre-activation z=w·x+b.",
     "b78_preactivation(d1, d2, n5)", "15"),
    # (9/25 + 9/16) / 2 = 369/800
    ("b78_brier_score", "A forecaster gives probability p and observes outcome y∈{0,1} on (p,y)=[(2/5,1);(3/4,0)]. "
     "Find the Brier score B=Σ(p_j−y_j)²/N.", "b78_brier_score(d1, d2)", "369/800"),
    ("b79_power_ratio_f", "Q scales as Q∝x^−4. Under x→3/10·x, find the ratio Q(kx)/Q(x).",
     "b79_power_ratio_f(n1, n2, n3)", "10000/81"),
    ("b79_power_ratio_i", "Q scales as Q∝x^−6. Under x→8·x, find the ratio Q(kx)/Q(x).", "b79_power_ratio_i(n1, n2)",
     "1/262144"),
    # q₁ is a temperature, q₂ a length: a sum of unlike dimensions
    ("b79_sum_dimensionless", "q₁ has M=0, L=0, T=0, Θ=−1; q₂ has M=0, L=1, T=0, Θ=0. Decide whether the sum Q=q₁+q₂ "
     "is dimensionless. Answer dimensionless or not_dimensionless.",
     "b79_sum_dimensionless(n1, n2, n3, n4, n5, n6, n7, n8)", "not_dimensionless"),
    ("b79_sum_dimensionless", "q₁ has M=0, L=0, T=0, Θ=0; q₂ has M=0, L=0, T=0, Θ=0. Decide whether the sum Q=q₁+q₂ "
     "is dimensionless. Answer dimensionless or not_dimensionless.",
     "b79_sum_dimensionless(n1, n2, n3, n4, n5, n6, n7, n8)", "dimensionless"),
    # exponents add: M¹L³T⁻⁴
    ("b79_product_dimensionless", "q₁ has M=1, L=2, T=−2, Θ=0; q₂ has M=0, L=1, T=−2, Θ=0. Decide whether the product "
     "Q=q₁·q₂ is dimensionless. Answer dimensionless or not_dimensionless.",
     "b79_product_dimensionless(n1, n2, n3, n4, n5, n6, n7, n8)", "not_dimensionless"),
    ("b79_product_dimensionless", "q₁ has M=1, L=2, T=−2, Θ=0; q₂ has M=−1, L=−2, T=2, Θ=0. Decide whether the product "
     "Q=q₁·q₂ is dimensionless. Answer dimensionless or not_dimensionless.",
     "b79_product_dimensionless(n1, n2, n3, n4, n5, n6, n7, n8)", "dimensionless"),
    ("b79_tank_rate_iii", "A tank obeys dS/dt=r_in−c·S with r_in=2, c=5, S=5. Find dS/dt.",
     "b79_tank_rate_iii(n1, n2, n3)", "-23"),
    ("b79_tank_rate_ffi", "A tank obeys dS/dt=r_in−c·S with r_in=3/2, c=1/2, S=1. Find dS/dt.",
     "b79_tank_rate_ffi(n1, n2, n3, n4, n5)", "1"),
    ("b79_spring_extension_ii", "At equilibrium, k·x=mg with k=5 and mg=15. Find x.", "b79_spring_extension_ii(n1, n2)",
     "3"),
    ("b79_spring_extension_fi", "At equilibrium, k·x=mg with k=7/2 and mg=40. Find x.",
     "b79_spring_extension_fi(n1, n2, n3)", "80/7"),
    # 2 · (−1/100) + (−3) · (−1/25) = −2/100 + 12/100
    ("b79_sensitivity", "Q depends on parameters with exponents e=[2,−3]. Under fractional shifts d=[−1/100,−1/25], "
     "find the first-order relative change σ=Σe_i·d_i.", "b79_sensitivity(d1, d2)", "1/10"),
    # C = 4 · 15/2 = 9 · 10/3 = 30; I(5) = 30/25
    ("b79_inverse_square_predict", "A model has I·r²=C for data (r,I)=[(2,15/2),(3,10/3)]. Predict I at r=5.",
     "b79_inverse_square_predict(d1, n7)", "6/5"),
])
def test_references_agree_with_hand_values(ex, op_name, question, op_line, want):
    assert reference(op_name, question, op_line) == want
    lane = op_lane("x.1", "t", f"op: {op_line}")
    bodies = [c.filled.body for c in OC.fill_variants(lane, question)]
    assert [r.out for r in ex.run_many(bodies)] == [want + "\n"] * len(bodies)


@pytest.mark.parametrize("question,op_line,match", [
    # the interval the op line reads ([1, 0]: the 1 of `1-2x`) is not the one the prose function states
    ("Let f(x)=1-2x on [−1,0]. Use the midpoint rule with n=2 subintervals to find ∫f dx.",
     "b77_midpoint_rule(e1, n1, n4, n5)", "is not the domain"),
    ("Let f(x)=1-x on [−1,1]. Use the trapezoid rule with n=0 subintervals to find ∫f dx.",
     "b77_trapezoid_rule(e1, n2, n3, n4)", "cut in n ≥ 1 parts"),
    ("Let f satisfy f'(x)=−5 and |Δx|≤1/50 near x, with |Δy|≤|f'(x)|·|Δx| by the first-order bound. Given f(x)=0, "
     "decide whether the relative error ρ=|Δy|/|f(x)| is defined. If defined, give ρ; if not, give rel_undefined.",
     "b77_relative_error_ifi(n1, n2, n3, n4)", "f\\(x\\) ≠ 0"),
    # k = 1, n = 2 over θ ∈ {1/3, 1/2, 2/3}: L(1/3) = L(2/3) = 2/9 < L(1/2) = 1/4 is fine; k = 2, n = 4 over {1/4, 3/4}
    ("A coin shows k=2 heads in n=4 tosses. Candidates 0..1 are θ∈[1/4,3/4] in order. Find the index of the θ that "
     "maximises the likelihood L(θ)=θ^k(1−θ)^(n−k).", "b78_mle_index(n1, n2, n3, d1, n8)", "tie"),
    ("Let p have p₀=1/2, p₁=1/3 and q have q₀=1, q₁=0 (probability distributions). Decide whether the KL divergence "
     "D(p‖q)=Σp_i·log₂(p_i/q_i) is finite. Answer finite or infinite.",
     "b78_kl_finite_ff_ii(n1, n2, n3, n4, n5, n6)", "not a probability distribution"),
    ("An estimator T targets θ=1 and takes value x with probability P(x) over the pairs (x,P): (−1,1/3), (2,1/3). Find "
     "its mean squared error MSE=E[(T−θ)²].", "b78_mse_i(n1, d1, n5, n6, n7)", "are not a distribution"),
    ("Models 0..1 have (loss,‖w‖²)=[(5,4), (6,3)]. With λ=1, find the index of the model minimising J=loss+λ·‖w‖².",
     "b78_penalized_argmin_i(n1, d1, n6)", "tie"),
    ("Let w=[−3,1,2], x=[−3,4], b=2. Find the pre-activation z=w·x+b.", "b78_preactivation(d1, d2, n6)", "length"),
    ("A forecaster gives probability p and observes outcome y∈{0,1} on (p,y)=[(2/5,2);(3/4,0)]. Find the Brier score "
     "B=Σ(p_j−y_j)²/N.", "b78_brier_score(d1, d2)", "outcome"),
    ("A model has I·r²=C for data (r,I)=[(2,15/2),(3,7/2)]. Predict I at r=5.", "b79_inverse_square_predict(d1, n7)",
     "one C"),
])
def test_refusals_are_named(question, op_line, match):
    lane = op_lane("x.1", "t", f"op: {op_line}")
    with pytest.raises(OC.CompileError, match=match) as exc:
        OC.fill_variants(lane, question)
    assert exc.value.code in {"op_arg_type", "no_emitter"}, exc.value


@pytest.mark.parametrize("question,op_line,want", [
    # 79.15 seed 1: C = 25·12/5 = 1·60 = 9·20/3 = 60, so I(2) = 60/4 = 15
    ("A model has I·r²=C for data (r,I)=[(5,12/5),(1,60),(3,20/3)]. Predict I at r=2.",
     "b79_inverse_square_predict(d1, n9)", "15"),
    # 78.15: J = 4 + 1/4·7/2 = 39/8 against 6 + 1/4·2 = 13/2 and 9/2 + 1/4·5 = 23/4: model 0
    ("Models 0..2 have (loss,‖w‖²)=[(4,7/2), (6,2), (9/2,5)]. With λ=1/4, find the index of the model minimising "
     "J=loss+λ·‖w‖².", "b78_penalized_argmin_f(n1, d1, n10, n11)", "0"),
])
def test_a_mixed_tuple_column_compiles_and_every_variant_prints_the_value(ex, question, op_line, want):
    """A tuple column with an integer and a fraction (`(1,60)` beside `(5,12/5)`): `compile._unify` types it by
    element since W-API2 (3f2124b), so these draws are no longer excluded. Every variant runs to the hand value."""
    lane = op_lane("x.1", "t", f"op: {op_line}")
    bodies = [c.filled.body for c in OC.fill_variants(lane, question)]
    assert len(bodies) == 2 and [r.out for r in ex.run_many(bodies)] == [want + "\n"] * 2


def _variant(base: str, name: str, emitters: tuple, reference=None) -> R.Op:
    good = R.lookup(base)

    def parity(rng):
        c = R.case(good.parity(rng))
        return R.Case(c.question, name + c.op_line[len(base):], c.declare, c.wording)
    return R.Op(name, good.params, good.result_type, emitters, good.comparator, good.why, good.words, parity,
                reference or good.reference, module="breadth_b_test")


def test_parity_catches_a_trapezoid_rule_without_halved_end_points(ex):
    """Falsification: h·Σ f(xᵢ) over every node with weight 1 (the end points not halved)."""
    def unhalved(f, a, b, n):
        x, node, *_ = BB._quadrature_args("b77_trapezoid_rule", f, a, b, n)
        return R.Prog((f"h = {BB._step(a, b, n, 'Fraction')}",),
                      R.expr(f"h * sum(({R.src(node)}).subs({x}, {a.py} + i * h) for i in range({n.py} + 1))"))
    good = R.lookup("b77_trapezoid_rule")
    try:
        R.register(lambda: _variant("b77_trapezoid_rule", "b77_trapezoid_rule_broken",
                                    good.python_emitters + (R.Emitter("unhalved", unhalved),)))
        failures, _, _ = parity_failures(R.lookup("b77_trapezoid_rule_broken"), ex, n=30)
        assert any("emitters disagree" in f[2] for f in failures), failures[:2]
        assert not any("static check" in f[2] for f in failures), failures[:2]  # wrong by its value, not its text
    finally:
        R.unregister("b77_trapezoid_rule_broken")


def test_parity_catches_a_brier_score_without_the_square(ex):
    """Falsification: Σ|pⱼ − yⱼ|/N, the mean absolute error, where the lane asks the mean squared one."""
    def absolute(outcomes, pairs):
        BB._brier_parts("b78_brier_score", outcomes, pairs)
        return R.Prog((f"forecasts = {pairs.ordered()}",), "Fraction(sum(abs(p - y) for p, y in forecasts), len(forecasts))",
                      consumed=("0", "1"))
    good = R.lookup("b78_brier_score")
    try:
        R.register(lambda: _variant("b78_brier_score", "b78_brier_score_broken",
                                    good.python_emitters + (R.Emitter("absolute", absolute),)))
        failures, _, _ = parity_failures(R.lookup("b78_brier_score_broken"), ex, n=30)
        assert any("emitters disagree" in f[2] for f in failures), failures[:2]
    finally:
        R.unregister("b78_brier_score_broken")


def test_parity_catches_a_wrong_kl_reference(ex):
    """Falsification of the oracle: finite when the support of q lies in the support of p (the inclusion reversed)."""
    def reversed_support(*args):
        vals = [BB._val(a) for a in args]
        p, q = _dists("fff", "ffi", vals)
        return "finite" if {i for i, v in enumerate(q) if v > 0} <= {i for i, v in enumerate(p) if v > 0} \
            else "infinite"
    try:
        R.register(lambda: _variant("b78_kl_finite_fff_ffi", "b78_kl_finite_fff_ffi_broken",
                                    R.lookup("b78_kl_finite_fff_ffi").python_emitters, reversed_support))
        failures, _, _ = parity_failures(R.lookup("b78_kl_finite_fff_ffi_broken"), ex, n=30)
        assert any("reference" in f[2] for f in failures), failures[:2]
    finally:
        R.unregister("b78_kl_finite_fff_ffi_broken")


def _dists(p_shape: str, q_shape: str, vals: list) -> tuple:
    """The entries of p and q from an op's flat numbers (a fraction is two numbers, an integer one)."""
    out, i = [], 0
    for shape in (p_shape, q_shape):
        dist = []
        for s in shape:
            dist.append(Fraction(vals[i]) if s == "i" else Fraction(vals[i]) / vals[i + 1])
            i += 1 if s == "i" else 2
        out.append(dist)
    return tuple(out)
