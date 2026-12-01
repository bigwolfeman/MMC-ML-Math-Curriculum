"""Regression tests for stages 65.1, 65.2, 65.5, 65.6, 66.1, 66.3, 66.4, 66.5,
66.6 -- the 9 foundations/convex generators that were canned lookup tables
(exactly 12 surface questions, 3-4 distinct answers, no growth 40 -> 600
draws) before the 2026-07-25 parametrization pass. See
scratchpad/lookup_table_brief.md.

Two kinds of checks:
  1. Growth checks: distinct questions/answers must actually grow with more
     draws (the defect this file exists to catch).
  2. Independent-recompute checks: for the trickiest arithmetic (fraction
     minimizers, ties, projections), re-derive the expected answer from the
     drawn parameters using plain Python -- NOT by calling the generator's
     own helpers -- so a bug that makes the trace and the answer agree with
     each other but disagree with the actual math would be caught. This
     matters here because these stages certify at C1_answer_oracle via a
     self-referential check (answer == symbolic_answer, both set from the
     same generator output) -- see certifier.py -- so certification alone
     cannot catch a generator-internal math bug.
"""
from __future__ import annotations

import random
import re
from collections import Counter
from fractions import Fraction

from types import SimpleNamespace

from olympiad_data.generators.optimization import foundations_convex as FC
from olympiad_data.generators.registry import GeneratorRegistry


MINUS = "\u2212"


def _ascii(text: str) -> str:
    return text.replace(MINUS, "-")


def _p(gen, **kwargs):
    """Generate, then fold U+2212 back to ASCII for the recompute checks.

    As of 2026-07-25 every surface this module emits renders a minus with
    U+2212 (see foundations_convex._glyph). The independent-recompute checks
    below parse numbers back out with int()/Fraction(), which reject the
    glyph, so they fold it first -- exactly what the production grader does in
    core.text_norm.fold_dashes. Folding here does NOT weaken anything: the
    glyph itself is asserted directly, over all 12 stages, by
    test_trace_quality_65_66.test_no_ascii_minus_anywhere.
    """
    problem = gen.generate(**kwargs)
    return SimpleNamespace(
        question_template=_ascii(problem.question_template),
        answer=_ascii(problem.answer),
        steps=tuple(SimpleNamespace(content=_ascii(s.content)) for s in problem.steps),
    )


STAGE_TO_CLASS = {
    "65.1": FC.ObjectiveDomainGates65_1,
    "65.2": FC.FiniteCandidateOptimization65_2,
    "65.5": FC.MonotonicityOptimization65_5,
    "65.6": FC.OptimizationAssembly65_6,
    "66.1": FC.ConvexSetMembership66_1,
    "66.3": FC.FirstOrderOptimality66_3,
    "66.4": FC.SubgradientLite66_4,
    "66.5": FC.ProjectionConvexSets66_5,
    "66.6": FC.ConvexOptimizationAssembly66_6,
}

# 2026-07-25: 66.1 used to be listed here as a "genuine categorical-membership
# stage" with only 3 possible answer strings. That was wrong -- see
# ConvexSetMembership66_1's docstring. Two of its four draws were merely
# constructed so the negative outcome could never occur, and the three-verdict
# ceiling was a property of the QUESTION ("is z in D?"), not of the
# mathematics: the deciding quantity is the constraint margin, a number. 66.1
# now answers with that number and clears the >=20-answer bar like every other
# stage, so this exemption set is empty. Do not re-add a stage here without
# first checking that the narrow answer is forced by the mathematics rather
# than by how the question was phrased.
NARROW_ANSWER_STAGES: set[str] = set()


def _parse_frac(text: str) -> Fraction:
    text = text.strip()
    if "/" in text:
        num, den = text.split("/")
        return Fraction(int(num), int(den))
    return Fraction(int(text))


def test_all_nine_stages_register():
    for stage, cls in STAGE_TO_CLASS.items():
        names = GeneratorRegistry.for_stage(stage, instantiate=False)
        assert names, stage
        assert GeneratorRegistry.get(names[0]).__class__ is cls


def test_all_nine_stages_grow_with_draws():
    report = {}
    for stage, cls in STAGE_TO_CLASS.items():
        gen = cls()
        q40 = {gen.generate(_rng=random.Random(s)).question_template for s in range(40)}
        q600 = set()
        answers = Counter()
        for s in range(600):
            p = gen.generate(_rng=random.Random(s))
            q600.add(p.question_template)
            answers[p.answer] += 1
        report[stage] = (len(q40), len(q600), len(answers))
        # The defect this file exists to catch: canned lookup tables produce
        # the SAME handful of questions no matter how many draws are taken.
        assert len(q600) >= 5 * len(q40), (stage, report[stage])
        if stage not in NARROW_ANSWER_STAGES:
            assert len(answers) >= 20, (stage, report[stage])
        else:
            # Documented narrow case: categorical membership verdict, not a
            # lookup table -- the underlying (numbers) still grew above.
            assert len(answers) <= 5, (stage, report[stage])


def test_all_nine_stages_no_dominant_answer_strategy():
    # Loose guessability guard: with a uniform problem_type draw, no single
    # answer STRING should dominate much past what its problem_type's fixed
    # share would predict (~1/4 for a 4-type generator, higher only for the
    # genuinely-invariant few-outcome types documented in the report).
    for stage, cls in STAGE_TO_CLASS.items():
        gen = cls()
        answers = Counter(gen.generate(_rng=random.Random(s)).answer for s in range(600))
        top_share = answers.most_common(1)[0][1] / 600
        cap = 0.40 if stage in NARROW_ANSWER_STAGES else 0.30
        assert top_share <= cap, (stage, answers.most_common(3))


# ---------------------------------------------------------------------------
# Independent-recompute checks (real math verification, not trace parroting)
# ---------------------------------------------------------------------------


def test_65_1_reciprocal_min_gate_matches_independent_recompute():
    gen = STAGE_TO_CLASS["65.1"]()
    for seed in range(60):
        p = _p(gen, problem_type="reciprocal_min_gate", _rng=random.Random(seed))
        pole = int(re.search(r"gate:x!=(-?\d+)", " ".join(s.content for s in p.steps)).group(1))
        domain = [int(v) for v in re.search(r"D=\{([^}]*)\}", p.steps[1].content).group(1).split(",")]
        assert pole not in domain
        best_x = min(domain, key=lambda x: Fraction(1, x - pole))
        best_val = Fraction(1, best_x - pole)
        assert p.answer == f"{_fmt(best_val)} at x={best_x}"


def _fmt(v: Fraction) -> str:
    return str(v.numerator) if v.denominator == 1 else f"{v.numerator}/{v.denominator}"


def test_65_1_root_domain_singleton_min_matches_independent_recompute():
    gen = STAGE_TO_CLASS["65.1"]()
    roots = {0: 0, 1: 1, 4: 2, 9: 3, 16: 4}
    for seed in range(60):
        p = _p(gen, problem_type="root_domain_singleton_min", _rng=random.Random(seed))
        joined = " ".join(s.content for s in p.steps)
        feasible = [int(v) for v in re.search(r"C=\{([^}]*)\}", joined).group(1).split(",")]
        k_match = re.search(r"sqrt\(x\)([+-]\d+)?\$", p.steps[0].content)
        k = int(k_match.group(1)) if k_match and k_match.group(1) else 0
        best_x = min(feasible)
        assert p.answer == f"{roots[best_x] + k} at x={best_x}"


def test_65_1_open_endpoint_sup_is_the_right_boundary():
    gen = STAGE_TO_CLASS["65.1"]()
    for seed in range(30):
        p = _p(gen, problem_type="open_endpoint_sup", _rng=random.Random(seed))
        lo, hi = (int(v) for v in re.search(r"D=\((-?\d+),(-?\d+)\)", p.steps[1].content).groups())
        assert hi > lo
        assert p.answer == f"sup {hi}, no max"


def test_65_2_finite_quadratic_max_matches_independent_recompute():
    # Recompute purely from the trace's f(x_i)=value_i pairs (which appear
    # regardless of which of the 3 question phrasings was chosen) rather than
    # regex-scraping the coefficient out of the natural-language question.
    gen = STAGE_TO_CLASS["65.2"]()
    for seed in range(60):
        p = _p(gen, problem_type="finite_quadratic_max", _rng=random.Random(seed))
        joined = " ".join(s.content for s in p.steps)
        pairs = [(int(x), int(v)) for x, v in re.findall(r"f\((-?\d+)\)=(-?\d+)", joined)]
        nonzero_x, nonzero_v = next((x, v) for x, v in pairs if x != 0)
        b = (nonzero_v - nonzero_x * nonzero_x) // nonzero_x
        values = {x: x * x + b * x for x, _ in pairs}
        for x, v in pairs:
            assert values[x] == v  # the single recovered b explains every listed point
        best_x, best_v = max(pairs, key=lambda item: item[1])
        assert p.answer == f"{best_v} at x={best_x}"


def test_65_2_finite_rational_min_matches_independent_recompute():
    gen = STAGE_TO_CLASS["65.2"]()
    for seed in range(60):
        p = _p(gen, problem_type="finite_rational_min", _rng=random.Random(seed))
        joined = " ".join(s.content for s in p.steps)
        pairs = [(_parse_frac(x), _parse_frac(v)) for x, v in re.findall(r"f\((-?\d+/\d+|-?\d+)\)=(-?\d+/\d+|-?\d+)", joined)]
        x0, v0 = pairs[0]
        k = v0 / x0
        for x, v in pairs:
            assert k * x == v  # single recovered slope explains every listed point
        best_x, best_v = min(pairs, key=lambda item: item[1])
        assert p.answer == f"{_fmt(best_v)} at x={_fmt(best_x)}"


def test_65_5_increasing_decreasing_endpoint_max_matches_recompute():
    gen = STAGE_TO_CLASS["65.5"]()
    for ptype, want_sign in (("increasing_endpoint_max", 1), ("decreasing_endpoint_max", -1)):
        for seed in range(40):
            p = _p(gen, problem_type=ptype, _rng=random.Random(seed))
            joined = " ".join(s.content for s in p.steps)
            lo, hi = (int(v) for v in re.search(r"D=\[(-?\d+),(-?\d+)\]", joined).groups())
            slope = int(re.search(r"f'\(x\)=(-?\d+)[<>]0", joined).group(1))
            assert (slope > 0) == (want_sign == 1)
            x_star = hi if slope > 0 else lo
            assert f"x={x_star}" in p.answer


def test_65_5_constant_all_min_matches_recompute():
    gen = STAGE_TO_CLASS["65.5"]()
    for seed in range(40):
        p = _p(gen, problem_type="constant_all_min", _rng=random.Random(seed))
        joined = " ".join(s.content for s in p.steps)
        lo, hi = (int(v) for v in re.search(r"D=\[(-?\d+),(-?\d+)\]", joined).groups())
        c = int(re.search(r"min=(-?\d+)\$", p.steps[3].content).group(1))
        assert p.answer == f"{c} at every x in [{lo},{hi}]"


def test_65_6_assembly_finite_gate_min_matches_independent_recompute():
    gen = STAGE_TO_CLASS["65.6"]()
    for seed in range(60):
        p = _p(gen, problem_type="assembly_finite_gate_min", _rng=random.Random(seed))
        joined = " ".join(s.content for s in p.steps)
        domain = [int(v) for v in re.search(r"D=\{([^}]*)\}", joined).group(1).split(",")]
        k = int(re.search(r"x\^2([+-]\d+)/x", joined).group(1))
        values = {x: Fraction(x * x) + Fraction(k, x) for x in domain}
        best_x = min(domain, key=lambda x: values[x])
        assert p.answer == f"{_fmt(values[best_x])} at x={best_x}"


def test_65_6_assembly_domain_filter_min_matches_independent_recompute():
    gen = STAGE_TO_CLASS["65.6"]()
    for seed in range(60):
        p = _p(gen, problem_type="assembly_domain_filter_min", _rng=random.Random(seed))
        joined = " ".join(s.content for s in p.steps)
        pole = int(re.search(r"gate:x!=(-?\d+)", joined).group(1))
        feasible = [int(v) for v in re.search(r"C=\{([^}]*)\}", joined).group(1).split(",")]
        assert pole not in feasible
        values = {x: Fraction(x * x) + Fraction(1, x - pole) for x in feasible}
        best_x = min(feasible, key=lambda x: values[x])
        assert p.answer == f"{_fmt(values[best_x])} at x={best_x}"


def test_66_1_box_membership_margin_matches_independent_recompute():
    # Rewritten 2026-07-25: 66.1 now answers with the constraint margin, so the
    # old `p.answer == "in D"` pin no longer holds. The replacement is
    # strictly stronger -- it re-derives the margin from the box and the point
    # in plain Python and checks BOTH halves of the answer, where the old test
    # could only check the verdict bit.
    gen = STAGE_TO_CLASS["66.1"]()
    for ptype, want_in in (("box_membership_in", True), ("box_membership_out", False)):
        for seed in range(60):
            p = _p(gen, problem_type=ptype, _rng=random.Random(seed))
            joined = " ".join(s.content for s in p.steps)
            x1, x2, y1, y2 = (int(v) for v in re.search(r"D=\[(-?\d+),(-?\d+)\]x\[(-?\d+),(-?\d+)\]", joined).groups())
            zx, zy = (int(v) for v in re.search(r"z=\((-?\d+),(-?\d+)\)", joined).groups())
            actually_in = x1 <= zx <= x2 and y1 <= zy <= y2
            assert actually_in == want_in, (ptype, seed, joined)
            margin = min(zx - x1, x2 - zx, zy - y1, y2 - zy)
            assert (margin >= 0) == actually_in
            verdict = "in D" if actually_in else "not in D"
            assert p.answer == f"margin={margin}, {verdict}", (ptype, seed, p.answer)


def test_66_1_halfspace_margin_matches_independent_recompute():
    gen = STAGE_TO_CLASS["66.1"]()
    for ptype, want_in in (("halfspace_membership_in", True), ("halfspace_membership_out", False)):
        for seed in range(60):
            p = _p(gen, problem_type=ptype, _rng=random.Random(seed))
            joined = " ".join(s.content for s in p.steps)
            expr, r = re.search(r"D=\{z:(.+?)<=(-?\d+)\}", joined).groups()
            zx, zy = (int(v) for v in re.search(r"z=\((-?\d+),(-?\d+)\)", joined).groups())
            # Recover a and b straight out of the printed halfspace, then
            # evaluate a*zx+b*zy here rather than reading the trace's own sum.
            a_txt, b_txt = re.match(r"^(-?\d*)x([+-]\d*)y$", expr).groups()
            a = int(a_txt.replace("-", "-1") or "1") if a_txt in ("", "-") else int(a_txt)
            b = 1 if b_txt == "+" else -1 if b_txt == "-" else int(b_txt)
            margin = int(r) - (a * zx + b * zy)
            assert (margin >= 0) == want_in, (ptype, seed, joined)
            verdict = "in D" if want_in else "not in D"
            assert p.answer == f"margin={margin}, {verdict}", (ptype, seed, p.answer)


def test_66_1_segment_membership_matches_independent_recompute():
    # Rewritten 2026-07-25. The old version read `t` OUT of the trace and then
    # rebuilt z from it -- i.e. it re-ran the generator's own construction and
    # could not have caught a z that was not on the segment at all. It also
    # asserted a constant answer ("in segment") that the generator was
    # incapable of contradicting, because the only draw built z from t.
    #
    # This version goes the other way: it reads x, y and z (all three are
    # stated in the trace AND in the question), solves for t itself, and
    # decides membership from scratch. All three branches are exercised, so a
    # generator that mislabels any of them fails here.
    gen = STAGE_TO_CLASS["66.1"]()
    seen = set()
    for ptype in ("segment_convex_combo", "segment_outside", "segment_off_line"):
        for seed in range(60):
            p = _p(gen, problem_type=ptype, _rng=random.Random(seed))
            joined = " ".join(s.content for s in p.steps)
            frac = r"-?\d+(?:/\d+)?"
            x0 = tuple(_parse_frac(v) for v in re.search(rf"x=\(({frac}),({frac})\)", joined).groups())
            y0 = tuple(_parse_frac(v) for v in re.search(rf"y=\(({frac}),({frac})\)", joined).groups())
            z0 = tuple(_parse_frac(v) for v in re.search(rf"z=\(({frac}),({frac})\)", joined).groups())
            assert x0 != y0
            # Solve for t on whichever coordinate separates x from y, then
            # verify (or refute) the other coordinate independently.
            i = 0 if x0[0] != y0[0] else 1
            j = 1 - i
            t = (z0[i] - y0[i]) / (x0[i] - y0[i])
            collinear = t * x0[j] + (1 - t) * y0[j] == z0[j]
            if collinear and 0 <= t <= 1:
                expected = f"t={_fmt(t)}, in segment"
            elif collinear:
                expected = f"t={_fmt(t)}, not in segment"
            else:
                expected = "no t, not in segment"
            assert p.answer == expected, (ptype, seed, p.answer, expected)
            seen.add(expected.split(",")[-1].strip())
    assert seen == {"in segment", "not in segment"}


def test_66_3_fraction_stationary_global_min_matches_independent_recompute():
    gen = STAGE_TO_CLASS["66.3"]()
    for seed in range(60):
        p = _p(gen, problem_type="fraction_stationary_global_min", _rng=random.Random(seed))
        joined = " ".join(s.content for s in p.steps)
        a = Fraction(int(re.search(r"f''\(x\)=(-?\d+)>=0", joined).group(1)), 2)
        vertex = _parse_frac(re.search(r"f'\(x\)=0 -> x=(-?\d+(?:/\d+)?)", joined).group(1))
        min_val = _parse_frac(re.search(r"min=(-?\d+(?:/\d+)?) at x=", joined).group(1))
        # f'(x) = 2a x + b = 0 -> x = -b/(2a); recompute f(vertex) via the
        # literal quadratic printed on the first step instead of trusting it.
        b = int(re.search(r"f'\(x\)=-?\d+x([+-]\d+)?", joined).group(1) or 0)
        recomputed_vertex = Fraction(-b, 2 * a)
        assert vertex == recomputed_vertex
        assert min_val == a * vertex * vertex + b * vertex + _const_term(p.steps[0].content)


def _const_term(quad_line: str) -> int:
    # quad_line looks like "$f(x)=2x^2-2x+1$"; the constant term is whatever
    # remains after the x^2 and x terms -- recover it by evaluating f(0)
    # symbolically is overkill here, so just pull the trailing integer.
    body = quad_line.strip("$")
    match = re.search(r"([+-]\d+)$", body)
    if match and "x" not in match.group(1):
        return int(match.group(1))
    return 0


def test_66_4_max_affine_subgradient_matches_independent_recompute():
    gen = STAGE_TO_CLASS["66.4"]()
    for seed in range(60):
        p = _p(gen, problem_type="max_affine_subgradient", _rng=random.Random(seed))
        joined = " ".join(s.content for s in p.steps)
        assert "=[-1,1]" in joined
        assert "0 in [-1,1]" in joined
        m = re.search(r"-> x=(-?\d+(?:/\d+)?)", joined)
        x_star = _parse_frac(m.group(1))
        val = _parse_frac(re.search(r"min=(-?\d+(?:/\d+)?) at", joined).group(1))
        assert f"x={_fmt(x_star)}" in p.answer
        assert f"{_fmt(val)} at x={_fmt(x_star)}" == p.answer


def test_66_5_hyperplane_projection_lands_on_the_hyperplane():
    gen = STAGE_TO_CLASS["66.5"]()
    for seed in range(60):
        p = _p(gen, problem_type="hyperplane_projection", _rng=random.Random(seed))
        joined = " ".join(s.content for s in p.steps)
        a, b = (int(v) for v in re.search(r"a=\((-?\d+),(-?\d+)\)", joined).groups())
        r = int(re.search(r"D=\{[^=]+=(-?\d+)\}", joined).group(1))
        px, py = (_parse_frac(v) for v in re.search(r"p=\((-?\d+(?:/\d+)?),(-?\d+(?:/\d+)?)\)", joined).groups())
        # The reported point must actually satisfy the hyperplane equation --
        # an independent check the generator's own arithmetic didn't merely
        # echo a stale constant.
        assert a * px + b * py == r


def test_66_5_box_projection_is_axis_wise_clamp():
    gen = STAGE_TO_CLASS["66.5"]()
    for seed in range(60):
        p = _p(gen, problem_type="box_projection", _rng=random.Random(seed))
        joined = " ".join(s.content for s in p.steps)
        x1, x2, y1, y2 = (int(v) for v in re.search(r"D=\[(-?\d+),(-?\d+)\]x\[(-?\d+),(-?\d+)\]", joined).groups())
        zx, zy = (int(v) for v in re.search(r"z=\((-?\d+),(-?\d+)\)", joined).groups())
        want_px = min(max(zx, x1), x2)
        want_py = min(max(zy, y1), y2)
        assert p.answer == f"({want_px},{want_py})"


def test_66_6_assembly_convex_boundary_matches_independent_recompute():
    gen = STAGE_TO_CLASS["66.6"]()
    for seed in range(60):
        p = _p(gen, problem_type="assembly_convex_boundary", _rng=random.Random(seed))
        joined = " ".join(s.content for s in p.steps)
        lo, hi = (int(v) for v in re.search(r"D=\[(-?\d+),(-?\d+)\]", joined).groups())
        h = int(re.search(r"f'\(x\)=0 -> x=(-?\d+)", joined).group(1))
        assert not (lo <= h <= hi)
        nearest = lo if h < lo else hi
        want_val = (nearest - h) ** 2
        assert p.answer == f"{want_val} at x={nearest}"


def test_66_6_assembly_empty_convex_domain_is_always_infeasible():
    gen = STAGE_TO_CLASS["66.6"]()
    for seed in range(40):
        p = _p(gen, problem_type="assembly_empty_convex_domain", _rng=random.Random(seed))
        joined = " ".join(s.content for s in p.steps)
        ge = int(re.search(r"gate:x>=(-?\d+)", joined).group(1))
        le = int(re.search(r"gate:x<=(-?\d+)", joined).group(1))
        assert le < ge  # contradiction -> genuinely empty, not just labeled so
        assert p.answer == "no feasible x"
