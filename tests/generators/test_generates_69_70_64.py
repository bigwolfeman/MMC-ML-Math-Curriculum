"""Regression tests for the lookup-table widening fix on 69.7, 70.1, 70.4,
70.6 (src/olympiad_data/generators/optimization/numerical_sequential.py) and
64.13 (src/olympiad_data/generators/geometry/curved_geometry_bridge.py).

Before this fix each stage's default (problem_type=None) draw round-robined
4 hardcoded canned instances, so distinct questions/answers never grew with
more draws (see scratchpad/lookup_table_brief.md). The fix widens the DEFAULT
draw only; explicit problem_type= calls still route through the original
per-case builder (see numerical_sequential._RANDOM_DEFAULT_GENERATORS and the
identical pattern already used for 70.3/70.5), so the pre-existing pinned
tests in test_stage69_70_optimization.py / test_stage64_curved_geometry_bridge.py
are untouched by this change (except the two 64.13 literal-answer pins that
this brief explicitly widened -- converted to recompute checks there).

Four kinds of assertions here:
  * saturation: distinct questions/answers MUST grow with more draws (the
    scripts/audit_canned_instances.py methodology).
  * no-shortcut: no no-reasoning strategy (first/last/max/min number,
    constant answer) beats ~35% (scripts/audit_cheap_solver.py's panel).
  * correctness: the widened draws still compute the RIGHT answer, checked
    by an INDEPENDENT recomputation from the operands parsed out of the
    trace/question (not "the code agrees with itself").
  * certification: 0 failures across many draws (C1_answer_oracle gate).
"""

from __future__ import annotations

import random
import re
import sys
from collections import Counter
from fractions import Fraction
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(REPO_ROOT / "scripts"))

from audit_cheap_solver import STRATEGIES, _numbers  # noqa: E402

from olympiad_data.certification.certifier import build_certification_report  # noqa: E402
from olympiad_data.core.text_norm import fold_dashes  # noqa: E402
from olympiad_data.generators.registry import GeneratorRegistry  # noqa: E402
import olympiad_data.generators  # noqa: E402,F401


STAGES = {
    "69.7": "stage69_ml_assembly_69_7",
    "70.1": "stage70_bellman_70_1",
    "70.4": "stage70_dp_optimization_70_4",
    "70.6": "stage70_sequential_assembly_70_6",
    "64.13": "curved_geometry_assembly_64_13",
}

THRESHOLD = 0.35
_FRAC_RE = r"-?\d+(?:/\d+)?"


def _frac(text: str) -> Fraction:
    return Fraction(fold_dashes(text.strip()))


def _parse_pi(token: str) -> Fraction:
    token = fold_dashes(token.strip())
    if token == "0":
        return Fraction(0)
    match = re.fullmatch(r"(-)?(\d+)?π(?:/(\d+))?", token)
    assert match, token
    sign = -1 if match.group(1) else 1
    numerator = int(match.group(2)) if match.group(2) else 1
    denominator = int(match.group(3)) if match.group(3) else 1
    return sign * Fraction(numerator, denominator)


def _trace(problem) -> str:
    return "\n".join(step.content for step in problem.steps)


# ---------------------------------------------------------------------------
# Saturation: distinct questions/answers must grow with more draws.
# ---------------------------------------------------------------------------


def test_no_longer_a_lookup_table():
    for stage, name in STAGES.items():
        gen = GeneratorRegistry.get(name)
        q40 = {gen.generate(_rng=random.Random(s)).question_template for s in range(40)}
        q600, answers = set(), Counter()
        for s in range(600):
            problem = gen.generate(_rng=random.Random(s))
            q600.add(problem.question_template)
            answers[str(problem.answer)] += 1

        assert len(q600) >= 5 * len(q40), (stage, len(q40), len(q600))
        assert len(answers) >= 19, (stage, len(answers))
        modal_share = answers.most_common(1)[0][1] / sum(answers.values())
        assert modal_share <= 0.35, (stage, modal_share, answers.most_common(3))


# ---------------------------------------------------------------------------
# No-shortcut: no no-reasoning strategy scores above ~35%.
# ---------------------------------------------------------------------------


def test_no_trivial_strategy_shortcut():
    for stage, name in STAGES.items():
        gen = GeneratorRegistry.get(name)
        questions, answers = [], []
        for seed in range(600):
            problem = gen.generate(_rng=random.Random(seed))
            questions.append(fold_dashes(problem.question_template))
            answers.append(fold_dashes(str(problem.answer)).strip())

        scores = {
            strategy: sum(1 for q, a in zip(questions, answers) if fn(_numbers(q)) == a) / len(answers)
            for strategy, fn in STRATEGIES.items()
        }
        scores["constant_answer"] = Counter(answers).most_common(1)[0][1] / len(answers)
        best_strategy, best_score = max(scores.items(), key=lambda kv: kv[1])
        assert best_score < THRESHOLD, (stage, best_strategy, best_score)


# ---------------------------------------------------------------------------
# Correctness: independent recomputation from the sampled operands.
# ---------------------------------------------------------------------------


def test_69_7_ml_assembly_recomputes():
    gen = GeneratorRegistry.get(STAGES["69.7"])
    pattern = re.compile(
        rf"w_0=({_FRAC_RE}); y=({_FRAC_RE}); lambda=({_FRAC_RE}); eta=({_FRAC_RE})"
    )
    for seed in range(400):
        problem = gen.generate(_rng=random.Random(seed))
        w0, y, lam, eta = (Fraction(m) for m in pattern.search(fold_dashes(problem.question_template)).groups())
        grad = (w0 - y) + lam * w0
        w1 = w0 - eta * grad
        j1 = Fraction(1, 2) * (w1 - y) ** 2 + Fraction(1, 2) * lam * w1 ** 2

        def _fmt(value: Fraction) -> str:
            return str(value.numerator) if value.denominator == 1 else f"{value.numerator}/{value.denominator}"

        assert fold_dashes(problem.answer) == f"w_1={_fmt(w1)},J_1={_fmt(j1)}"


def test_70_1_bellman_recomputes():
    gen = GeneratorRegistry.get(STAGES["70.1"])
    pattern = re.compile(rf"(?:mode=(min); )?Q\(a\)=({_FRAC_RE}); Q\(b\)=({_FRAC_RE})")
    for seed in range(400):
        problem = gen.generate(_rng=random.Random(seed))
        mode, qa_s, qb_s = pattern.search(fold_dashes(problem.question_template)).groups()
        qa, qb = Fraction(qa_s), Fraction(qb_s)
        best = min(qa, qb) if mode == "min" else max(qa, qb)
        acts = [name for name, value in (("a", qa), ("b", qb)) if value == best]

        def _fmt(value: Fraction) -> str:
            return str(value.numerator) if value.denominator == 1 else f"{value.numerator}/{value.denominator}"

        assert fold_dashes(problem.answer) == f"V={_fmt(best)},a*=" + "{" + ",".join(acts) + "}"


def test_70_4_dp_optimization_recomputes():
    gen = GeneratorRegistry.get(STAGES["70.4"])
    pattern = re.compile(
        r"knapsack; C=(-?\d+); items=\((-?\d+),(-?\d+)\),\((-?\d+),(-?\d+)\)"
    )
    for seed in range(400):
        problem = gen.generate(_rng=random.Random(seed))
        capacity, w1, v1, w2, v2 = (int(x) for x in pattern.search(fold_dashes(problem.question_template)).groups())

        f1_at_c = v1 if capacity >= w1 else 0
        if capacity >= w2:
            remainder = capacity - w2
            f1_at_rem = v1 if remainder >= w1 else 0
            opt = max(f1_at_c, v2 + f1_at_rem)
        else:
            opt = f1_at_c

        assert problem.answer == f"opt={opt}"


def test_70_6_sequential_assembly_recomputes():
    gen = GeneratorRegistry.get(STAGES["70.6"])
    pattern = re.compile(rf"Q\(train\)=({_FRAC_RE}); Q\(wait\)=({_FRAC_RE})")
    terminal_seen = False
    for seed in range(400):
        problem = gen.generate(_rng=random.Random(seed))
        if fold_dashes(problem.answer) == "V=0,a*={}":
            terminal_seen = True
            assert problem.problem_type == "stage70_sequential_assembly_terminal"
            continue
        train_s, wait_s = pattern.search(fold_dashes(problem.question_template)).groups()
        train, wait = Fraction(train_s), Fraction(wait_s)
        best = max(train, wait)
        acts = [name for name, value in (("train", train), ("wait", wait)) if value == best]

        def _fmt(value: Fraction) -> str:
            return str(value.numerator) if value.denominator == 1 else f"{value.numerator}/{value.denominator}"

        assert fold_dashes(problem.answer) == f"V={_fmt(best)},a*=" + "{" + ",".join(acts) + "}"
    assert terminal_seen, "terminal edge case never sampled in 400 draws"


def test_64_13_poincare_to_distance_recomputes():
    gen = GeneratorRegistry.get(STAGES["64.13"])
    for seed in range(200):
        problem = gen.generate(problem_type="poincare_to_distance", _rng=random.Random(seed))
        k = int(re.fullmatch(r"ln\((\d+)\)", problem.answer).group(1))
        r = Fraction(k - 1, k + 1)
        r2 = r * r
        q = 1 - r2
        x0 = (1 + r2) / q
        assert f"r²={r2},q=1−r²={q}" in _trace(problem)
        assert f"cosh(d)={x0}" in _trace(problem)


def test_64_13_sphere_excess_area_recomputes():
    gen = GeneratorRegistry.get(STAGES["64.13"])
    angle_pattern = re.compile(r"A=(.+),B=(.+),C=(.+)")
    radius_pattern = re.compile(r"^R=(\d+)$")
    for seed in range(200):
        problem = gen.generate(problem_type="sphere_excess_area", _rng=random.Random(seed))
        lines = [step.content.strip("$") for step in problem.steps]
        a_txt, b_txt, c_txt = angle_pattern.match(lines[0]).groups()
        radius = int(radius_pattern.match(lines[4]).group(1))
        total = _parse_pi(a_txt) + _parse_pi(b_txt) + _parse_pi(c_txt)
        excess = total - 1
        expected_area = radius * radius * excess
        assert _parse_pi(problem.answer) == expected_area


def test_64_13_cone_section_volume_recomputes():
    gen = GeneratorRegistry.get(STAGES["64.13"])
    for seed in range(200):
        problem = gen.generate(problem_type="cone_section_volume", _rng=random.Random(seed))
        height = int(re.search(r"\$z=(-?\d+)\$", _trace(problem)).group(1))
        expected = Fraction(height**3, 3)
        assert _parse_pi(problem.answer) == expected


def test_64_13_projective_parallel_verdict_recomputes():
    gen = GeneratorRegistry.get(STAGES["64.13"])
    line_pattern = re.compile(
        r"l=\((-?\d+),(-?\d+),(-?\d+)\),m=\((-?\d+),(-?\d+),(-?\d+)\)"
    )
    intersect_seen, parallel_seen = False, False
    for seed in range(200):
        problem = gen.generate(problem_type="projective_parallel_verdict", _rng=random.Random(seed))
        raw = fold_dashes(_trace(problem))
        # The trace DISPLAYS l=(a,b,-c) for the line ax+by+c=0 (matches the
        # generator's l_vec=_triple(a1,b1,-c1)); recover the internal c used
        # by the cross-product formula by negating the displayed 3rd entry.
        a1, b1, c1_disp, a2, b2, c2_disp = (int(x) for x in line_pattern.search(raw).groups())
        c1, c2 = -c1_disp, -c2_disp
        cross_z = a1 * b2 - a2 * b1
        if cross_z == 0:
            parallel_seen = True
            assert problem.answer == "parallel"
        else:
            intersect_seen = True
            cross_x = b1 * c2 - b2 * c1
            cross_y = c1 * a2 - c2 * a1
            x, y = Fraction(cross_x, cross_z), Fraction(cross_y, cross_z)

            def _fmt(value: Fraction) -> str:
                return str(value.numerator) if value.denominator == 1 else f"{value.numerator}/{value.denominator}"

            assert fold_dashes(problem.answer) == f"({_fmt(x)},{_fmt(y)})"
    assert parallel_seen and intersect_seen, "both branches must be reachable in 200 draws"


# ---------------------------------------------------------------------------
# Certification: 0 failures.
# ---------------------------------------------------------------------------


def test_certification_zero_failures():
    for stage, name in STAGES.items():
        gen = GeneratorRegistry.get(name)
        for seed in range(300):
            problem = gen.generate(_rng=random.Random(seed))
            report = build_certification_report(problem)
            assert report.accepted, (
                stage,
                problem.problem_type,
                problem.answer,
                [c.message for c in report.checks if c.status.name != "VERIFIED"],
            )
