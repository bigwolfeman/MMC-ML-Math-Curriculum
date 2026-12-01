"""Regression tests for the trivial-solver shortcut fixes on stages 50-56.

Covers the 11 stages owned by this pass (see scratchpad/shortcut_fix_brief.md):
50.3.2, 50.4, 52.4, 52.6.3, 52.6.4, 54.1, 54.2.2, 54.2.4, 55.5.4, 56.3, 56.4.

Two kinds of assertions, mirroring the sibling 62-70/38-47 shortcut suites:
  * no-shortcut: a panel of no-reasoning strategies (first/last/max/min number,
    constant answer) must not beat ~35% on any of these stages any more (the
    gate from scripts/audit_cheap_solver.py), except 52.6.3 (p-series
    convergence) and 54.2.4 (diagonalizability verdict) which are genuinely
    binary predicates -- documented, not forced below their ~50% floor.
  * correctness: the widened/rebalanced/reject-resampled draws still compute
    the RIGHT answer, checked via an INDEPENDENT recomputation from the
    sampled operands parsed back out of the rendered question (not "the code
    agrees with itself"). Matrix stages (54.1/54.2.2) are cross-checked
    against sympy, a library the generator's hand-rolled cofactor/Jordan-
    block construction never calls.

Also gates certification (0 failures, olympiad_certified policy, no z3) since
54.1/54.2.2 changed their cert_payload shape (2x2 -> 3x3) and the matching
oracle recompute in certification/oracles/rounded_closure.py had to change
with them.
"""

from __future__ import annotations

import random
import re
import sys
from collections import Counter
from fractions import Fraction
from pathlib import Path

import pytest
import sympy

REPO_ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(REPO_ROOT / "scripts"))

from audit_cheap_solver import STRATEGIES, _numbers  # noqa: E402

import olympiad_data.generators  # noqa: E402,F401
from olympiad_data.certification import build_certification_report  # noqa: E402
from olympiad_data.core.text_norm import fold_dashes  # noqa: E402
from olympiad_data.generators.registry import GeneratorRegistry  # noqa: E402

SAMPLES = 1500
# True (large-n) worst-class rates after the fix top out around 33-35% for
# the rebalanced 3-way verdicts (52.4, 52.6.4, 54.2.2 are each an outcome-
# first draw over exactly 3 answers, so ~1/3 is the natural floor); 0.37
# gives headroom for n=1500 sampling noise without masking a real regression.
THRESHOLD = 0.37
# Minimum distinct answers expected per stage: the 3-way verdict stages
# (52.4/52.6.4/54.2.2) have EXACTLY 3 possible answers by construction, the
# rest have a genuinely numeric answer space and should show more variety.
MIN_UNIQ = {"52.4": 3, "52.6.4": 3, "54.2.2": 3}

_INT_RE = re.compile(r"-?\d+")


def _ints(text: str) -> list[int]:
    return [int(x) for x in _INT_RE.findall(fold_dashes(text))]


def _gen(stage: str):
    name = GeneratorRegistry.for_stage(stage, instantiate=False)[0]
    return GeneratorRegistry.get(name)


def _audit(stage: str, samples: int = SAMPLES):
    gen = _gen(stage)
    questions, answers = [], []
    for seed in range(samples):
        problem = gen.generate(_rng=random.Random(seed))
        questions.append(fold_dashes(problem.question_template))
        answers.append(fold_dashes(str(problem.answer)).strip())
    scores = {
        strat: sum(1 for q, a in zip(questions, answers) if fn(_numbers(q)) == a) / len(answers)
        for strat, fn in STRATEGIES.items()
    }
    modal = Counter(answers).most_common(1)[0]
    scores["constant_answer"] = modal[1] / len(answers)
    return scores, len(set(answers)), answers


# --------------------------------------------------------------------------
# no-shortcut gate
# --------------------------------------------------------------------------
@pytest.mark.parametrize(
    "stage",
    ["50.3.2", "50.4", "52.4", "52.6.4", "54.1", "54.2.2", "55.5.4", "56.3", "56.4"],
)
def test_no_trivial_strategy_beats_threshold(stage):
    scores, uniq, _ = _audit(stage)
    worst_strategy, worst_value = max(scores.items(), key=lambda kv: kv[1])
    assert worst_value <= THRESHOLD, (stage, worst_strategy, worst_value, scores)
    assert uniq >= MIN_UNIQ.get(stage, 4), (stage, uniq)


def test_52_6_3_is_no_longer_a_binary_floor():
    """52.6.3 was carved out as "genuinely binary" -- and the carve-out was
    wrong.

    The old reasoning: "does Sigma 1/n^p converge" has only 2 answers, so
    ~50% constant_answer is a floor that cannot be lowered without changing
    what the stage asks. Two things were missed. First, the stage was not
    worth 50% at all: it printed `p=1/3` in the question, so comparing that
    one labelled field to 1 scored **100%** over 400 draws. Second, changing
    what the stage asks was always available -- the verdict now carries the
    margin `p−1` that decides it, which is the quantity the trace derives
    anyway.

    Balance was never the problem; a balanced coin is still a coin. What the
    metric needed was an answer that cannot be produced without doing the
    work. See `test_verdict_stages_carry_a_witness.py` for the same conversion
    applied across the other verdict stages, including 71.7, which teaches
    this identical test and now shares this answer format.
    """
    scores, uniq, _ = _audit("52.6.3")
    assert uniq >= 15, uniq
    assert scores["constant_answer"] <= 0.35, scores


def test_54_2_4_is_a_documented_balanced_binary_floor():
    """54.2.4 (repeated-eigenvalue diagonalizable/defective verdict) is a
    genuine yes/no predicate (widening the OUTCOME SPACE would require asking
    for the geometric multiplicity number instead -- that's 54.2.2, a sibling
    stage, not this one), drawn with a 50/50 coin, so this is already at its
    balanced floor.

    2026-07-25: the balance was always fine, but at the old 2x2 size the coin
    was VISIBLE -- diagonalizable ⟺ A=λI ⟺ off-diagonal 0, so the verdict cost
    no linear algebra.  The builder now draws a 3x3 whose verdict is the sign
    of a 2x2 minor; the floor assertion below is unchanged, and
    ``test_54_2_4_diagonalizability_verdict_is_correct`` checks against sympy
    rather than against the old off-diagonal shortcut."""
    scores, uniq, _ = _audit("54.2.4")
    assert uniq == 2
    assert 0.40 <= scores["constant_answer"] <= 0.60, scores


# --------------------------------------------------------------------------
# correctness: independent recomputation from the parsed operands
# --------------------------------------------------------------------------
def test_50_3_2_euler_reduction_is_correct():
    gen = _gen("50.3.2")
    for seed in range(300):
        p = gen.generate(_rng=random.Random(seed))
        m = re.search(r"a=(-?\d+), E=(-?\d+), n=(-?\d+)", fold_dashes(p.question_template))
        assert m, p.question_template
        a, e, n = (int(g) for g in m.groups())
        assert pow(a, e, n) == int(fold_dashes(p.answer))


def test_50_4_modulus_selection_is_correct():
    gen = _gen("50.4")
    saw_none = saw_root = False
    for seed in range(300):
        p = gen.generate(_rng=random.Random(seed))
        m = re.search(r"r=(-?\d+), m=(-?\d+)", fold_dashes(p.question_template))
        assert m, p.question_template
        r, mm = (int(g) for g in m.groups())
        answer = fold_dashes(p.answer)
        squares = {(x * x) % mm for x in range(mm)}
        if r % mm in squares:
            saw_root = True
            x = int(answer)
            assert (x * x) % mm == r % mm
        else:
            saw_none = True
            assert answer == "none"
    assert saw_none and saw_root  # both branches are actually exercised


def test_52_4_continuity_classification_is_correct():
    gen = _gen("52.4")
    for seed in range(300):
        p = gen.generate(_rng=random.Random(seed))
        text = fold_dashes(p.question_template)
        lims = re.findall(r"lim[⁻⁺]=(-?\d+)", text)
        assert len(lims) == 2, text
        lL, lR = (int(v) for v in lims)
        fc = int(re.search(r"f\(c\)=(-?\d+)", text).group(1))
        if lL != lR:
            expected = "jump"
        elif fc == lL:
            expected = "continuous"
        else:
            expected = "removable"
        assert p.answer == expected, (text, p.answer, expected)


def test_52_6_3_p_series_verdict_is_correct():
    """The exponent now has to be read off the series, not a `p=` label.

    That the old regex (`p=(-?\\d+)/(-?\\d+)`) no longer matches the question
    IS the fix -- it was the shortcut. Here the exponent is recovered from the
    series notation the model must also parse, and both the verdict and its
    witness are checked against it.
    """
    gen = _gen("52.6.3")
    for seed in range(300):
        p = gen.generate(_rng=random.Random(seed))
        text = fold_dashes(p.question_template)
        assert "p=" not in text, f"seed {seed}: exponent handed over: {text}"
        m = re.search(r"1/n\^\((-?\d+)/(-?\d+)\)|1/n\^(-?\d+)", text)
        assert m, text
        if m.group(3) is not None:
            pn, pd = int(m.group(3)), 1
        else:
            pn, pd = int(m.group(1)), int(m.group(2))
        expected_verdict = "converges" if pn > pd else "diverges"
        margin = Fraction(pn, pd) - 1
        expected = f"{expected_verdict},p−1={margin}".replace("-", "−")
        assert fold_dashes(str(p.answer)) == fold_dashes(expected), (
            seed, p.answer, expected
        )


def test_52_6_4_comparison_test_verdict_is_correct():
    gen = _gen("52.6.4")
    for seed in range(300):
        p = gen.generate(_rng=random.Random(seed))
        text = fold_dashes(p.question_template)
        m = re.search(r"a_n=1/\(n\^(\d+)([+-])(\d+)\), b_n=1/n\^(\d+)", text)
        assert m, text
        s_a, sign, k, s_b = m.groups()
        assert s_a == s_b
        s = int(s_a)
        below = sign == "+"
        b_conv = s >= 2
        if below:
            expected = "converges" if b_conv else "inconclusive"
        else:
            expected = "diverges" if not b_conv else "inconclusive"
        assert p.answer == expected, (text, p.answer, expected)


def _parse_matrix(text: str) -> list[list[int]]:
    m = re.search(r"A=\[\[(.+)\]\]", text)
    assert m, text
    rows_text = m.group(1).split("],[")
    return [[int(x) for x in row.split(",")] for row in rows_text]


def test_54_1_rank_nullity_matches_sympy():
    gen = _gen("54.1")
    ranks_seen = set()
    for seed in range(400):
        p = gen.generate(_rng=random.Random(seed))
        rows = _parse_matrix(fold_dashes(p.question_template))
        assert len(rows) == 3 and all(len(row) == 3 for row in rows)
        rank = sympy.Matrix(rows).rank()
        nullity = 3 - rank
        assert p.answer == f"{rank},{nullity}", (rows, p.answer)
        ranks_seen.add(rank)
    assert ranks_seen == {0, 1, 2, 3}  # the widened outcome space is real


def test_54_2_2_eigenbasis_size_matches_sympy():
    gen = _gen("54.2.2")
    sizes_seen = set()
    dims_seen = set()
    for seed in range(400):
        p = gen.generate(_rng=random.Random(seed))
        rows = _parse_matrix(fold_dashes(p.question_template))
        a_mat = sympy.Matrix(rows)
        n = a_mat.shape[0]
        total = sum(n - (a_mat - lam * sympy.eye(n)).rank() for lam in a_mat.eigenvals().keys())
        assert p.answer == str(total), (rows, p.answer)
        sizes_seen.add(total)
        dims_seen.add(n)
    # The reachable count is 1..n for whatever n the stage draws; asserting the
    # PROPERTY (rather than the literal {1,2,3} pinned when the stage was 3×3
    # only) keeps this true after the 2026-07-25 widening to n∈{3,4} and still
    # fails if any outcome becomes unreachable.
    assert sizes_seen == set(range(1, max(dims_seen) + 1)), (sizes_seen, dims_seen)
    assert dims_seen == {3, 4}, dims_seen


def test_54_2_4_diagonalizability_verdict_is_correct():
    """Verdict must match sympy, and must NOT be readable off a single entry.

    Pre-2026-07-25 the stage drew [[L,c],[0,L]], where diagonalizable ⟺ c=0 --
    the old assertion here literally WAS that shortcut, so it could not have
    detected that the stage was free.  It now draws a 3×3 whose verdict is a
    2×2 minor, and this test checks the answer against sympy instead.
    """
    gen = _gen("54.2.4")
    verdicts = set()
    for seed in range(300):
        p = gen.generate(_rng=random.Random(seed))
        rows = _parse_matrix(fold_dashes(p.question_template))
        a_mat = sympy.Matrix(rows)
        n = a_mat.shape[0]
        total = sum(n - (a_mat - lam * sympy.eye(n)).rank() for lam in a_mat.eigenvals())
        expected = "diagonalizable" if total == n else "defective"
        assert p.answer == expected, (rows, p.answer)
        # a repeated eigenvalue is the whole premise of the stage
        assert len(a_mat.eigenvals()) < n, rows
        verdicts.add(expected)
    assert verdicts == {"diagonalizable", "defective"}, verdicts


def test_55_5_4_lcs_length_matches_independent_dp():
    gen = _gen("55.5.4")
    for seed in range(400):
        p = gen.generate(_rng=random.Random(seed))
        m = re.search(r"s=([a-z]+), t=([a-z]+)", fold_dashes(p.question_template))
        assert m, p.question_template
        s, t = m.groups()
        # independent LCS via functools.lru_cache recursion, not the
        # generator's own bottom-up table
        import functools

        @functools.lru_cache(maxsize=None)
        def lcs(i, j):
            if i == len(s) or j == len(t):
                return 0
            if s[i] == t[j]:
                return 1 + lcs(i + 1, j + 1)
            return max(lcs(i + 1, j), lcs(i, j + 1))

        assert int(p.answer) == lcs(0, 0)
        lcs.cache_clear()


def test_56_3_quotient_group_order_is_correct():
    import math

    gen = _gen("56.3")
    for seed in range(300):
        p = gen.generate(_rng=random.Random(seed))
        text = fold_dashes(p.question_template)
        m = re.search(r"G=Z_(\d+), H=.(-?\d+)", text)
        assert m, text
        n, h = (int(g) for g in m.groups())
        assert p.answer == str(math.gcd(h, n))


def test_56_4_quotient_ring_product_is_correct():
    gen = _gen("56.4")
    for seed in range(300):
        p = gen.generate(_rng=random.Random(seed))
        text = fold_dashes(p.question_template)
        m = re.search(r"ideal=\((\d+)\), a=(-?\d+), b=(-?\d+)", text)
        assert m, text
        d, a, b = (int(g) for g in m.groups())
        assert p.answer == str((a * b) % d)


# --------------------------------------------------------------------------
# certification: still 0 failures under the real oracle (not just self-check)
# --------------------------------------------------------------------------
@pytest.mark.parametrize(
    "stage",
    [
        "50.3.2", "50.4", "52.4", "52.6.3", "52.6.4",
        "54.1", "54.2.2", "54.2.4", "55.5.4", "56.3", "56.4",
    ],
)
def test_certification_zero_failures(stage):
    gen = _gen(stage)
    failures = []
    for seed in range(150):
        p = gen.generate(_rng=random.Random(seed))
        report = build_certification_report(p, policy="olympiad_certified", use_z3=False)
        if not report.accepted:
            failures.append((seed, report.checks))
    assert not failures, (stage, failures[:3])
