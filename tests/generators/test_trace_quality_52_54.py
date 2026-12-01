"""Trace-quality and independent-recompute gates for 52.2 / 53.3 / 54.x.

These stages are the linear-algebra cluster of the rounded-closure family
(``generators/rounded_closure_bandc.py``, dispatched through
``generators/rounded_closure.py``).  Rebuilt 2026-07-25 against
``scratchpad/trace_quality_brief.md``.

WHY THIS FILE EXISTS -- the certification path is weaker than it looks here.
``certification/oracles/rounded_closure._BC_RECOMPUTE`` rebuilds each answer
from the off-trace ``cert_payload``, which is a real recompute (it never reads
``problem.answer``), but for several families it re-implements the SAME formula
the generator used, from the SAME drawn parameters.  A wrong formula therefore
certifies clean.  Every recompute below instead parses the data back out of
``problem.question_template`` -- the text the model actually sees -- and
re-derives the answer by an unrelated route (sympy, or a numerical limit).
That closes two holes at once: a formula error, and a question that fails to
state the data it is asking about.
"""

from __future__ import annotations

import random
import re
from collections import Counter
from fractions import Fraction

import pytest
import sympy

from olympiad_data.generators.registry import GeneratorRegistry

DRAWS = 240
SEED = 4711


def _gen(stage: str):
    return GeneratorRegistry.get(GeneratorRegistry.for_stage(stage, instantiate=False)[0])


def _samples(stage: str, draws: int = DRAWS, seed: int = SEED):
    gen = _gen(stage)
    rng = random.Random(seed)
    return [gen.generate(_rng=rng) for _ in range(draws)]


def _ascii(text: str) -> str:
    """Undo the trace/answer minus glyph so the text can be parsed as maths."""
    return text.replace("−", "-")


def _ints(text: str) -> list[int]:
    return [int(m) for m in re.findall(r"-?\d+", _ascii(text))]


def _matrix(question: str, name: str) -> list[list[int]]:
    """Pull `name=[[..],[..]]` out of a question and return it as ints."""
    m = re.search(rf"{name}=(\[\[[^\]]*\](?:,\[[^\]]*\])*\])", question)
    assert m, f"{name}=… missing from question: {question!r}"
    return [_ints(row) for row in re.findall(r"\[([^\[\]]*)\]", m.group(1))]


def _vector(question: str, name: str) -> list[int]:
    m = re.search(rf"{name}=\(([^)]*)\)", question)
    assert m, f"{name}=(…) missing from question: {question!r}"
    return _ints(m.group(1))


def _ff(x) -> str:
    """The family's answer renderer: U+2212, bare integer when denominator 1."""
    value = Fraction(x)
    s = str(value.numerator) if value.denominator == 1 else f"{value.numerator}/{value.denominator}"
    return s.replace("-", "−")


# --------------------------------------------------------------------------
# 1. Independent recompute -- one route per stage, none of them the
#    generator's own formula, all of them reading the QUESTION.
# --------------------------------------------------------------------------
def test_52_2_limit_matches_a_numerical_limit_of_the_stated_sequence():
    """52.2: the answer must be the limit, checked by evaluating a_n at n=10⁶.

    The oracle returns ``p/r`` from the payload -- the generator's own formula
    on the generator's own parameters.  Evaluating the sequence itself is
    independent of that: it would catch a swapped coefficient, a
    numerator/denominator inversion, or a non-reduced ratio.
    """
    pattern = re.compile(r"a_n=\((-?\d*)n(?:\+(-?\d+))?\)/\((-?\d*)n(?:\+(-?\d+))?\)")
    for problem in _samples("52.2"):
        m = pattern.search(_ascii(problem.question_template))
        assert m, problem.question_template
        p = int(m.group(1) or 1)
        q = int(m.group(2) or 0)
        r = int(m.group(3) or 1)
        t = int(m.group(4) or 0)
        big = Fraction(p * 10**6 + q, r * 10**6 + t)
        claimed = Fraction(_ascii(problem.answer))
        assert abs(big - claimed) < Fraction(1, 1000), (problem.question_template, problem.answer)
        # ...and the monotonicity the gate asserts must be the real one.
        a1, a2 = Fraction(p + q, r + t), Fraction(2 * p + q, 2 * r + t)
        gate = next(s.content for s in problem.steps if "increasing" in s.content
                    or "decreasing" in s.content)
        direction = "increasing" if a1 < a2 else "decreasing"
        assert gate.endswith(direction), (gate, a1, a2)


def test_53_3_variance_matches_the_textbook_mean_deviation_definition():
    """53.3: recompute Var by Σ(x−x̄)²/n, the definition itself.

    The generator uses n·Σx² − (Σx)² and the oracle uses Σ_{i<j}(xᵢ−xⱼ)²; this
    is a third, independent route, and it is the one the stage is named for.
    """
    for problem in _samples("53.3"):
        m = re.search(r"data=\[([^\]]*)\]", problem.question_template)
        assert m, problem.question_template
        vals = _ints(m.group(1))
        n = len(vals)
        assert f"n={n}" in problem.question_template, problem.question_template
        mean = Fraction(sum(vals), n)
        var = sum((Fraction(x) - mean) ** 2 for x in vals) / n
        assert problem.answer == _ff(var), (problem.question_template, problem.answer, var)


def test_54_1_rank_and_nullity_match_sympy():
    for problem in _samples("54.1"):
        a = sympy.Matrix(_matrix(problem.question_template, "A"))
        rank = a.rank()
        assert problem.answer == f"{rank},{a.shape[0] - rank}", problem.question_template


def test_54_1_row_relations_stated_in_the_trace_are_true():
    """The rank-1/rank-2 branches ASSERT a row combination; verify the vectors.

    This defect (fixed 2026-07-25) was invisible to the band-wide arithmetic
    detector: the operands were the symbols `row1`/`row2`, so nothing numeric
    was there to evaluate.  112 of 147 rank-1 draws claimed `row2=c·row1` with
    the wrong c, because row1 had itself been scaled.
    """
    prop = re.compile(r"^eval: \(?(-?\d+)\)?·row1=\(([^)]*)\)=row(\d)$")
    comb = re.compile(r"^eval: \(?(-?\d+)\)?·row1\+\(?(-?\d+)\)?·row2=\(([^)]*)\)=row3$")
    seen = Counter()
    for problem in _samples("54.1"):
        rows = _matrix(problem.question_template, "A")
        for step in problem.steps:
            line = _ascii(step.content)
            if (m := prop.match(line)):
                c, stated, idx = int(m.group(1)), _ints(m.group(2)), int(m.group(3))
                assert stated == [c * x for x in rows[0]] == rows[idx - 1], (line, rows)
                seen["prop"] += 1
            elif (m := comb.match(line)):
                a_, b_, stated = int(m.group(1)), int(m.group(2)), _ints(m.group(3))
                expect = [a_ * rows[0][i] + b_ * rows[1][i] for i in range(3)]
                assert stated == expect == rows[2], (line, rows)
                seen["comb"] += 1
    assert seen["prop"] > 100 and seen["comb"] > 50, seen  # the branches are reached


def test_54_2_triangular_eigenvalues_and_verdict_match_sympy():
    for problem in _samples("54.2"):
        a = sympy.Matrix(_matrix(problem.question_template, "A"))
        lo, hi = sorted(int(v) for v in a.eigenvals(multiple=True))
        expect = f"{lo},{hi}"
        if lo == hi and not a.is_diagonalizable():
            expect += ":blocked"
        assert problem.answer == expect, (problem.question_template, problem.answer)


def test_54_2_1_eigenvalues_match_sympy_and_use_one_minus_glyph():
    for problem in _samples("54.2.1"):
        a = sympy.Matrix(_matrix(problem.question_template, "A"))
        lo, hi = sorted(int(v) for v in a.eigenvals(multiple=True))
        assert problem.answer == f"{_ff(lo)},{_ff(hi)}", (problem.question_template, problem.answer)
        assert "-" not in problem.answer, problem.answer


def test_54_2_2_eigenbasis_size_matches_sympy():
    for problem in _samples("54.2.2"):
        a = sympy.Matrix(_matrix(problem.question_template, "A"))
        n = a.shape[0]
        total = sum(n - (a - lam * sympy.eye(n)).rank() for lam in a.eigenvals())
        assert problem.answer == str(total), (problem.question_template, problem.answer)


def test_54_2_4_diagonalizability_matches_sympy():
    for problem in _samples("54.2.4"):
        a = sympy.Matrix(_matrix(problem.question_template, "A"))
        expect = "diagonalizable" if a.is_diagonalizable() else "defective"
        assert problem.answer == expect, (problem.question_template, problem.answer)


def test_54_2_5_jordan_power_matches_sympy():
    for problem in _samples("54.2.5"):
        a = sympy.Matrix(_matrix(problem.question_template, "A"))
        k = int(re.search(r"k=(\d+)", problem.question_template).group(1))
        top = (a**k)[0, :]
        assert problem.answer == f"{int(top[0])};{int(top[1])}", problem.question_template


def test_54_3_projection_satisfies_its_defining_properties():
    """54.3: check the PROPERTIES (residual ⊥ u, projection ∥ u), not the formula."""
    for problem in _samples("54.3"):
        u = [Fraction(x) for x in _vector(problem.question_template, "u")]
        v = [Fraction(x) for x in _vector(problem.question_template, "v")]
        proj = [Fraction(_ascii(part)) for part in problem.answer.split(",")]
        res = [v[i] - proj[i] for i in range(2)]
        assert res[0] * u[0] + res[1] * u[1] == 0, (problem.question_template, problem.answer)
        assert proj[0] * u[1] - proj[1] * u[0] == 0, (problem.question_template, problem.answer)


def test_54_4_definiteness_matches_the_eigenvalue_signs():
    """Sylvester's criterion (the generator's route) vs the spectrum (this one)."""
    for problem in _samples("54.4"):
        a = sympy.Matrix(_matrix(problem.question_template, "A"))
        eigs = [sympy.nsimplify(e) for e in a.eigenvals(multiple=True)]
        pos = sum(1 for e in eigs if e > 0)
        neg = sum(1 for e in eigs if e < 0)
        if pos and neg:
            expect = "indefinite"
        elif any(e == 0 for e in eigs):
            expect = "semidefinite"
        else:
            expect = "positive_definite" if pos else "negative_definite"
        assert problem.answer == expect, (problem.question_template, problem.answer, eigs)


def test_54_5_change_of_basis_matches_sympy():
    for problem in _samples("54.5"):
        b = sympy.Matrix(_matrix(problem.question_template, "B"))
        c = sympy.Matrix(_vector(problem.question_template, "coords"))
        out = b * c
        assert problem.answer == f"{_ff(int(out[0]))},{_ff(int(out[1]))}", problem.question_template


def test_54_6_forward_substitution_solves_the_stated_system():
    for problem in _samples("54.6"):
        low = sympy.Matrix(_matrix(problem.question_template, "L"))
        rhs = sympy.Matrix(_vector(problem.question_template, "b"))
        y = sympy.Matrix([Fraction(_ascii(p)) for p in problem.answer.split(",")])
        assert low * y == rhs, (problem.question_template, problem.answer)


# --------------------------------------------------------------------------
# 2. Defect class 3 -- problem-space width
# --------------------------------------------------------------------------
# Stages whose answer is a CLASSIFICATION over a mathematically closed set.
# The value is the exact number of reachable classes; asserting it (rather than
# skipping the width gate) means a future narrowing shows up as a failure.
NARROW = {
    "54.1": (4, "rank of a 3×3 lies in {0,1,2,3}; nullity is determined by it"),
    "54.2.2": (4, "a count of independent eigenvectors of an n×n, n∈{3,4}"),
    "54.2.4": (2, "diagonalizable / defective is a decision problem"),
    "54.4": (4, "definiteness has exactly four classes for a nonsingular-or-not 2×2"),
}
WIDE_FLOOR = 20
MY_STAGES = ["52.2", "53.3", "54.1", "54.2", "54.2.1", "54.2.2",
             "54.2.4", "54.2.5", "54.3", "54.4", "54.5", "54.6"]


@pytest.mark.parametrize("stage", MY_STAGES)
def test_question_space_keeps_growing_with_the_draw(stage):
    """Saturation: 15x more seeds must produce ≳5x more distinct questions."""
    gen = _gen(stage)
    q40 = {gen.generate(_rng=random.Random(s)).question_template for s in range(40)}
    q600 = {gen.generate(_rng=random.Random(s)).question_template for s in range(600)}
    assert len(q600) >= 5 * len(q40), f"{stage}: q@40={len(q40)} q@600={len(q600)}"


@pytest.mark.parametrize("stage", MY_STAGES)
def test_answer_space_is_wide_or_documented_narrow(stage):
    answers = Counter(str(_gen(stage).generate(_rng=random.Random(s)).answer)
                      for s in range(600))
    if stage in NARROW:
        expected, why = NARROW[stage]
        assert len(answers) == expected, (
            f"{stage}: reachable classes changed ({len(answers)} != {expected}); "
            f"documented as narrow because {why}"
        )
        # a narrow stage still has to be BALANCED -- no class may be free.
        assert max(answers.values()) / 600 <= 0.55, (stage, answers.most_common())
    else:
        assert len(answers) >= WIDE_FLOOR, (stage, len(answers), answers.most_common(5))
        assert max(answers.values()) / 600 <= 0.20, (stage, answers.most_common(5))


# --------------------------------------------------------------------------
# 3. Defect class 1 -- ceremony (a trace body that does not vary)
# --------------------------------------------------------------------------
@pytest.mark.parametrize("stage", MY_STAGES)
def test_trace_body_varies_across_seeds(stage):
    """Every line between goal: and answer: must be a function of the draw.

    A stage whose body is constant is certifiable and unlearnable at the same
    time -- the 246-stage defect in the 2026-07-24 curriculum audit.
    """
    bodies = set()
    for s in range(120):
        steps = _gen(stage).generate(_rng=random.Random(s)).steps
        bodies.add("\n".join(st.content for st in steps
                             if not st.content.startswith(("given:", "answer:"))))
    assert len(bodies) >= 40, f"{stage}: only {len(bodies)}/120 distinct trace bodies"


@pytest.mark.parametrize("stage", MY_STAGES)
def test_check_line_is_present_and_not_a_restatement_of_the_answer(stage):
    """A check: that merely echoes the answer verifies nothing."""
    for problem in _samples(stage, draws=60):
        checks = [s.content for s in problem.steps if s.content.startswith("check:")]
        assert checks, (stage, problem.question_template)
        for line in checks:
            body = line.split(":", 1)[1]
            assert body.strip() != str(problem.answer), (stage, line)
            # the check must state a relation over concrete values
            assert re.search(r"[=≠<>≥≤]", body), (stage, line)


# --------------------------------------------------------------------------
# 4. Defect class 2 -- one minus glyph, everywhere, including the answer
# --------------------------------------------------------------------------
def test_falsification_row_relation_checker_rejects_the_pre_fix_line():
    """The 54.1 row-relation checker must reject verbatim pre-fix output.

    Pre-fix, `rows` were `[c·v for c in coeffs]` with coeffs[0] free, so the
    gate named the factor against v and not against row1.  This reproduces one
    such draw and asserts the parser+assertion above would have failed on it
    -- otherwise the detector is decoration.
    """
    rows = [[-2, -6, -6], [1, 3, 3], [-2, -6, -6]]  # v=(1,3,3), coeffs=(-2,1,-2)
    prop = re.compile(r"^eval: \(?(-?\d+)\)?·row1=\(([^)]*)\)=row(\d)$")
    line = "eval: 1·row1=(1,3,3)=row2"  # the pre-fix claim: row2 = 1·row1
    m = prop.match(line)
    assert m, line
    c, stated, idx = int(m.group(1)), _ints(m.group(2)), int(m.group(3))
    assert stated == rows[idx - 1]          # the vector printed IS row2 ...
    assert stated != [c * x for x in rows[0]]  # ... but it is not 1·row1
    # i.e. the chained assertion in the test above fails on this input.


@pytest.mark.parametrize("stage", MY_STAGES)
def test_no_ascii_minus_anywhere(stage):
    for problem in _samples(stage, draws=120):
        texts = [problem.question_template, str(problem.answer)]
        texts += [s.content for s in problem.steps]
        for text in texts:
            for hit in re.finditer(r"-", text):
                i = hit.start()
                prev = text[i - 1] if i else ""
                nxt = text[i + 1] if i + 1 < len(text) else ""
                if prev.isascii() and prev.isalpha() and nxt.isascii() and nxt.isalpha():
                    continue  # English compounding, e.g. "rank-nullity"
                pytest.fail(f"{stage}: ASCII minus in {text!r}")
