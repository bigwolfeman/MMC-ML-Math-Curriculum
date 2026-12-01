"""Trace-quality gates for the stage 65/66 optimization band.

Companion to ``test_generates_65_66.py`` (which pins per-problem_type
arithmetic) and ``test_stage65_66_optimization.py`` (which pins registration
and answer shape). This file holds the whole-file invariants introduced by the
2026-07-25 trace-quality pass, plus the independent-recompute checks for the
four generators that pass rebuilt: 65.3, 65.4's cubic branch, 66.1 and 66.2.

Why an independent recompute is the only real correctness gate here: stages
63-70 certify through ``verify_computational_trace``, which checks the SHAPE of
a step (``$...$`` wrapper, non-empty, operation label, no ``<|S|>`` markers)
and nothing about its arithmetic. The only answer check that fires is
``_symbolic_answer_check``, and ``foundations_convex._problem`` sets both
``answer`` and ``symbolic_answer`` from the same ``_Case.answer`` string, so it
compares a string to itself. ``numeric_answer`` is ``None``, so the numeric
oracle never runs at all. A generator here can be arithmetically wrong and
still certify at C1_ANSWER_ORACLE on 100% of samples. These tests re-derive the
answers from the drawn parameters in plain Python, which is the actual gate.
"""
from __future__ import annotations

import random
import re
from collections import Counter
from fractions import Fraction

from olympiad_data.generators.optimization import foundations_convex as FC
from olympiad_data.generators.registry import GeneratorRegistry


MINUS = "−"

ALL_STAGES = {
    "65.1": FC.ObjectiveDomainGates65_1,
    "65.2": FC.FiniteCandidateOptimization65_2,
    "65.3": FC.QuadraticVertexOptimization65_3,
    "65.4": FC.BoundaryInteriorOptimization65_4,
    "65.5": FC.MonotonicityOptimization65_5,
    "65.6": FC.OptimizationAssembly65_6,
    "66.1": FC.ConvexSetMembership66_1,
    "66.2": FC.ConvexFunctionGates66_2,
    "66.3": FC.FirstOrderOptimality66_3,
    "66.4": FC.SubgradientLite66_4,
    "66.5": FC.ProjectionConvexSets66_5,
    "66.6": FC.ConvexOptimizationAssembly66_6,
}

# `-` used as a sign or a subtraction: attached to a digit, an opening paren or
# the word `inf`, and not part of an identifier or of the `->` arrow.
_ASCII_MINUS = re.compile(r"(?<![A-Za-z_])-(?=[\d(]|inf)")


def _ascii(text: str) -> str:
    return text.replace(MINUS, "-")


def _frac(text: str) -> Fraction:
    return Fraction(_ascii(text))


def _fmt(value: Fraction) -> str:
    value = Fraction(value)
    return str(value.numerator) if value.denominator == 1 else f"{value.numerator}/{value.denominator}"


def _surfaces(problem) -> list[str]:
    return [problem.question_template, problem.answer, *(s.content for s in problem.steps)]


def _joined(problem) -> str:
    return _ascii(" ".join(s.content for s in problem.steps))


# ---------------------------------------------------------------------------
# Whole-band notation and saturation invariants
# ---------------------------------------------------------------------------


def test_no_ascii_minus_anywhere_in_the_band():
    """One minus glyph, everywhere, in all 12 stages.

    Before 2026-07-25 every stage in this file emitted the ASCII hyphen while
    the rest of the corpus emits U+2212 (trace_notation.MINUS), so the same
    number was two different token sequences depending on which stage produced
    it. `scripts/audit_magic_steps.py` measured 48-100% ascii-minus per stage.
    """
    offenders = []
    for stage, cls in ALL_STAGES.items():
        gen = cls()
        for ptype in gen.problem_types:
            for seed in range(12):
                problem = gen.generate(problem_type=ptype, _rng=random.Random(seed))
                for surface in _surfaces(problem):
                    if _ASCII_MINUS.search(surface):
                        offenders.append((stage, ptype, surface))
    assert not offenders, offenders[:5]


def test_arrow_is_not_mangled_by_the_glyph_fold():
    """The one ASCII hyphen that is NOT a minus must survive the fold."""
    gen = ALL_STAGES["65.4"]()
    joined = " ".join(
        s.content
        for seed in range(20)
        for s in gen.generate(problem_type="cubic_boundary_interior_min", _rng=random.Random(seed)).steps
    )
    assert "->" in joined
    assert f"{MINUS}>" not in joined


def test_every_stage_saturates_and_spreads_its_answers():
    """q@600 >= 5*q@40 and >= 20 distinct answers, for all 12 stages.

    65.3 was a fixed pool (13 questions at 40 draws, 15 at 600, 4 answers);
    66.1 produced 3 answer strings and 66.2 produced 2. There is no documented
    narrow stage left in this file -- see ConvexSetMembership66_1's docstring
    for why 66.1's "only three verdicts are possible" claim did not hold.
    """
    report = {}
    for stage, cls in ALL_STAGES.items():
        gen = cls()
        q40 = {gen.generate(_rng=random.Random(s)).question_template for s in range(40)}
        q600, answers = set(), Counter()
        for seed in range(600):
            problem = gen.generate(_rng=random.Random(seed))
            q600.add(problem.question_template)
            answers[problem.answer] += 1
        report[stage] = (len(q40), len(q600), len(answers), answers.most_common(1)[0][1] / 600)
        assert len(q600) >= 5 * len(q40), (stage, report[stage])
        assert len(answers) >= 20, (stage, report[stage])
        assert report[stage][3] <= 0.30, (stage, report[stage], answers.most_common(3))


def test_no_answer_value_debuts_in_the_answer():
    """Defect class 1: a value the trace never produces.

    This is the file-local stand-in for ``Trace(strict_grounding=True)``, which
    cannot be switched on here without changing the DSL: stages 63-70 emit bare
    ``$...$`` calculation steps rather than the ``given:``/``eval:`` strategy
    grammar the Trace builder validates (they certify through
    ``verify_computational_trace``, a different verifier). The property is the
    same one -- a value may not appear for the first time inside the answer.

    The complementary half (the value must be produced by an ARITHMETIC line,
    not merely exhibited somewhere) is measured by
    ``scripts/audit_magic_steps.py`` and pinned below in
    ``test_magic_step_detector_rates``, so the two together cover what
    strict_grounding covers.
    """
    atom = re.compile(r"-?\d+(?:/\d+)?")
    offenders = []
    for stage, cls in ALL_STAGES.items():
        gen = cls()
        for ptype in gen.problem_types:
            for seed in range(20):
                problem = gen.generate(problem_type=ptype, _rng=random.Random(seed))
                body = _ascii(" ".join(s.content for s in problem.steps))
                question = _ascii(problem.question_template)
                known = set(atom.findall(body)) | set(atom.findall(question))
                for value in atom.findall(_ascii(problem.answer)):
                    if len(value.lstrip("-")) <= 1 and "/" not in value:
                        continue  # single digits collide by chance
                    if value not in known:
                        offenders.append((stage, ptype, seed, value, problem.answer))
    assert not offenders, offenders[:5]


def test_magic_step_detector_rates():
    """Run the shipped detector rather than reimplementing it.

    ``scripts/audit_magic_steps.py`` is the harness the 2026-07-25 brief names
    as gate 2. Importing it here turns its two rates into a regression pin:
    ``glyph_rate`` (ASCII vs U+2212) must be exactly 0 for every stage in the
    band, and ``uncomputed_rate`` must stay at or below the level measured
    after the rebuild.

    Nine of the twelve stages are at 0.000. The three residuals are NOT
    defects; each was read back to its generator, and all three are the
    detector's own first documented false positive -- a value whose debut is a
    restated GIVEN. 65.5 ``sup=25`` (the supremum of an open interval is the
    interval's own right endpoint, stated one line earlier in ``D=(lo,25)``),
    65.2 ``D={9/2,11/2,13/2}`` (the domain is quoted from the question), 65.1
    ``D=(4,10)`` (same).
    """
    import importlib.util
    from pathlib import Path

    path = Path(__file__).resolve().parents[2] / "scripts" / "audit_magic_steps.py"
    spec = importlib.util.spec_from_file_location("audit_magic_steps", path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)

    # Measured 2026-07-25 after the rebuild, rounded up. A stage crossing its
    # ceiling means a new value stopped being derived -- read the generator.
    uncomputed_ceiling = {
        "65.1": 0.06, "65.2": 0.13, "65.3": 0.01, "65.4": 0.01, "65.5": 0.22,
        "65.6": 0.01, "66.1": 0.01, "66.2": 0.01, "66.3": 0.01, "66.4": 0.01,
        "66.5": 0.01, "66.6": 0.01,
    }
    for stage in ALL_STAGES:
        row = module.audit_stage(stage, 120)
        assert row is not None, stage
        assert row["glyph_rate"] == 0.0, (stage, row["glyph_rate"], row["examples"])
        assert row["uncomputed_rate"] <= uncomputed_ceiling[stage], (stage, row)


# ---------------------------------------------------------------------------
# 65.3 -- independent recompute
# ---------------------------------------------------------------------------


def test_65_3_vertex_optimum_matches_independent_recompute():
    """Re-derive x_v and f(x_v) from the printed coefficients in plain Python.

    Covers both integer-vertex types and the fraction-vertex type. The
    coefficients are read out of the ``f(x)=...`` line, then the vertex and the
    optimum are computed here with the textbook formulas -- not by calling any
    generator helper.
    """
    gen = ALL_STAGES["65.3"]()
    for ptype in ("quadratic_vertex_min", "quadratic_vertex_max", "quadratic_fraction_vertex"):
        for seed in range(80):
            problem = gen.generate(problem_type=ptype, _rng=random.Random(seed))
            joined = _joined(problem)
            match = re.match(
                r"\$f\(x\)=(-?\d*)x\^2([+-]\d*)x([+-]\d+)\$", _ascii(problem.steps[0].content)
            )
            assert match, problem.steps[0].content
            a, b, c = (_coef(g) for g in match.groups())
            x_v = Fraction(-b, 2 * a)
            best = a * x_v * x_v + b * x_v + c
            assert (x_v.denominator != 1) == (ptype == "quadratic_fraction_vertex"), (ptype, seed, x_v)
            assert problem.answer == _ascii_to_glyph(f"{_fmt(best)} at x={_fmt(x_v)}"), (ptype, seed, joined)
            # The vertex formula line must substitute the drawn b and a, not
            # arrive with the quotient already formed (the pre-rebuild defect).
            assert re.search(rf"x_v=-b/\(2a\)=-\(?{b}\)?/\(2·\(?{a}\)?\)", joined), joined


def _coef(text: str) -> int:
    if text in ("", "+"):
        return 1
    if text == "-":
        return -1
    return int(text)


def _ascii_to_glyph(text: str) -> str:
    return text.replace("-", MINUS)


def test_65_3_interval_endpoint_optimum_matches_independent_recompute():
    gen = ALL_STAGES["65.3"]()
    for seed in range(80):
        problem = gen.generate(problem_type="quadratic_vertex_interval_endpoint", _rng=random.Random(seed))
        joined = _joined(problem)
        line = _ascii(problem.steps[0].content)
        match = re.match(r"\$f\(x\)=(?:\(x([+-]\d+)\)|x)\^2([+-]\d+)\$", line)
        assert match, line
        h, k = (-int(match.group(1)) if match.group(1) else 0), int(match.group(2))
        lo, hi = (int(v) for v in re.search(r"C=\{(-?\d+),(-?\d+)\}", joined).groups())
        mode = "min" if "min=" in joined else "max"
        assert not lo <= h <= hi, (seed, joined)  # the whole point of this type
        values = {x: (x - h) ** 2 + k for x in (lo, hi)}
        best = min(values.values()) if mode == "min" else max(values.values())
        x_star = min(x for x, v in values.items() if v == best)
        assert problem.answer == _ascii_to_glyph(f"{best} at x={x_star}"), (seed, joined)


def test_65_3_gate_linear_picks_the_endpoint_the_slope_points_at():
    gen = ALL_STAGES["65.3"]()
    modes = set()
    for seed in range(80):
        problem = gen.generate(problem_type="quadratic_gate_linear", _rng=random.Random(seed))
        joined = _joined(problem)
        assert "a=0" in joined  # degenerate branch must stay labelled as such
        m, c = _affine_coefs(_ascii(problem.steps[0].content))
        lo, hi = (int(v) for v in re.search(r"(?:inc|dec):\[(-?\d+),(-?\d+)\]", joined).groups())
        mode = "min" if "min=" in joined else "max"
        modes.add(mode)
        x_star = lo if (m > 0) == (mode == "min") else hi
        assert problem.answer == _ascii_to_glyph(f"{m * x_star + c} at x={x_star}"), (seed, joined)
    assert modes == {"min", "max"}  # both objectives are actually drawn


def _affine_coefs(line: str) -> tuple[int, int]:
    m_txt, c_txt = re.match(r"\$f\(x\)=(-?\d*)x([+-]\d+)\$", line).groups()
    return _coef(m_txt), int(c_txt)


# ---------------------------------------------------------------------------
# 65.4 cubic branch -- independent recompute
# ---------------------------------------------------------------------------


def test_65_4_cubic_boundary_interior_matches_independent_recompute():
    gen = ALL_STAGES["65.4"]()
    seen_ties = 0
    for seed in range(80):
        problem = gen.generate(problem_type="cubic_boundary_interior_min", _rng=random.Random(seed))
        joined = _joined(problem)
        coef = int(re.search(r"f'\(x\)=3x\^2-(\d+)", joined).group(1))
        lo, hi = (int(v) for v in re.search(r"D=\[(-?\d+),(-?\d+)\]", joined).groups())
        crit = [int(v) for v in re.search(r"f'\(x\)=0 -> x=(-?\d+),(-?\d+)", joined).groups()]
        # f'(x)=3x^2-coef vanishes at +-sqrt(coef/3): check the stated roots.
        for r in crit:
            assert 3 * r * r == coef, (seed, joined)
            assert lo <= r <= hi
        mode = "min" if "min=" in joined else "max"
        values = {x: x ** 3 - coef * x for x in (lo, *crit, hi)}
        best = min(values.values()) if mode == "min" else max(values.values())
        winners = sorted(x for x, v in values.items() if v == best)
        seen_ties += len(winners) > 1
        expected = f"{best} at x=" + ",".join(str(w) for w in winners)
        assert problem.answer == _ascii_to_glyph(expected), (seed, joined)


# ---------------------------------------------------------------------------
# 66.1 -- the narrowness claim, refuted with evidence
# ---------------------------------------------------------------------------


def test_66_1_both_membership_outcomes_are_reachable_per_geometry():
    """The pre-rebuild generator could not produce a halfspace miss or an
    off-segment point at ANY seed -- both draws were constructed so the
    negative outcome was unreachable. That is what made "only three verdicts
    are mathematically possible" look true. Assert both outcomes now occur for
    every set family."""
    gen = ALL_STAGES["66.1"]()
    verdicts = {"box": set(), "halfspace": set(), "segment": set()}
    for seed in range(400):
        problem = gen.generate(_rng=random.Random(seed))
        family = (
            "box" if problem.problem_type.startswith("box")
            else "halfspace" if problem.problem_type.startswith("halfspace") else "segment"
        )
        verdicts[family].add("out" if "not in" in problem.answer or "no t" in problem.answer else "in")
    assert verdicts["box"] == {"in", "out"}
    assert verdicts["halfspace"] == {"in", "out"}
    assert verdicts["segment"] == {"in", "out"}


def test_66_1_margin_sign_always_agrees_with_the_verdict():
    """The verdict must be a consequence of the reported number, on every draw."""
    gen = ALL_STAGES["66.1"]()
    for ptype in ("box_membership_in", "box_membership_out",
                  "halfspace_membership_in", "halfspace_membership_out"):
        for seed in range(60):
            problem = gen.generate(problem_type=ptype, _rng=random.Random(seed))
            margin, verdict = re.match(r"margin=(-?\d+), (not in D|in D)$", _ascii(problem.answer)).groups()
            assert (int(margin) >= 0) == (verdict == "in D"), (ptype, seed, problem.answer)


def test_66_1_off_line_draw_keeps_t_in_range():
    """The non-collinear branch must fail ONLY on the residual.

    If its t also fell outside [0,1] the two rejection reasons would be
    confounded and the second-coordinate check would be unnecessary -- i.e.
    ceremony, a line that cannot decide anything.
    """
    gen = ALL_STAGES["66.1"]()
    for seed in range(60):
        problem = gen.generate(problem_type="segment_off_line", _rng=random.Random(seed))
        joined = _joined(problem)
        frac = r"-?\d+(?:/\d+)?"
        x0 = tuple(_frac(v) for v in re.search(rf"x=\(({frac}),({frac})\)", joined).groups())
        y0 = tuple(_frac(v) for v in re.search(rf"y=\(({frac}),({frac})\)", joined).groups())
        z0 = tuple(_frac(v) for v in re.search(rf"z=\(({frac}),({frac})\)", joined).groups())
        i = 0 if x0[0] != y0[0] else 1
        j = 1 - i
        t = (z0[i] - y0[i]) / (x0[i] - y0[i])
        assert 0 <= t <= 1, (seed, t, joined)
        assert t * x0[j] + (1 - t) * y0[j] != z0[j], (seed, joined)
        assert problem.answer == "no t, not in segment"


# ---------------------------------------------------------------------------
# 66.2 -- independent recompute of the curvature
# ---------------------------------------------------------------------------


def test_66_2_second_derivative_matches_independent_recompute():
    gen = ALL_STAGES["66.2"]()
    for ptype in ("quadratic_convex_second_derivative", "concave_quadratic_not_convex"):
        for seed in range(80):
            problem = gen.generate(problem_type=ptype, _rng=random.Random(seed))
            a = _coef(re.match(r"\$f\(x\)=(-?\d*)x\^2", _ascii(problem.steps[0].content)).group(1))
            verdict = "convex" if 2 * a >= 0 else "not convex"
            assert _ascii(problem.answer) == f"f''={2 * a}, {verdict}", (ptype, seed, problem.answer)
            assert (ptype == "quadratic_convex_second_derivative") == (a > 0)


def test_66_2_hessian_eigenvalues_match_independent_recompute():
    gen = ALL_STAGES["66.2"]()
    for ptype in ("diagonal_hessian_convex", "diagonal_hessian_indefinite"):
        for seed in range(80):
            problem = gen.generate(problem_type=ptype, _rng=random.Random(seed))
            line = _ascii(problem.steps[0].content)
            p_txt, q_txt = re.match(r"\$f\(x,y\)=(-?\d*)x\^2([+-]\d*)y\^2\$", line).groups()
            p, q = _coef(p_txt), _coef(q_txt)
            lam_min = min(2 * p, 2 * q)
            verdict = "convex" if lam_min >= 0 else "not convex"
            assert _ascii(problem.answer) == f"lambda_min={lam_min}, {verdict}", (ptype, seed, problem.answer)


def test_66_2_cubic_convexity_region_is_the_true_half_line():
    """f''(x)=6a x+2b >= 0 defines a half-line whose direction flips with a."""
    gen = ALL_STAGES["66.2"]()
    directions = set()
    for seed in range(120):
        problem = gen.generate(problem_type="cubic_convex_region", _rng=random.Random(seed))
        line = _ascii(problem.steps[0].content)
        a_txt, b_txt = re.match(r"\$f\(x\)=(-?\d*)x\^3([+-]\d*)x\^2", line).groups()
        a, b = _coef(a_txt), _coef(b_txt)
        threshold = Fraction(-2 * b, 6 * a)
        expected = (
            f"convex on [{_fmt(threshold)},inf)" if a > 0
            else f"convex on (-inf,{_fmt(threshold)}]"
        )
        assert _ascii(problem.answer) == expected, (seed, problem.answer, expected)
        directions.add(a > 0)
        # Spot-check the boundary really is where f'' changes sign.
        for probe, want in ((threshold + 1, a > 0), (threshold - 1, a < 0)):
            assert (6 * a * probe + 2 * b >= 0) == want
    assert directions == {True, False}


def test_stage_registration_unchanged():
    for stage, cls in ALL_STAGES.items():
        names = GeneratorRegistry.for_stage(stage, instantiate=False)
        assert names, stage
        assert GeneratorRegistry.get(names[0]).__class__ is cls
