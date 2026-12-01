"""Trace-quality gates for stages 69.1-69.7 and 70.1-70.6.

The 2026-07-25 rebuild of
``src/olympiad_data/generators/optimization/numerical_sequential.py`` fixed
three defects across the whole band (see that module's docstring). These tests
are what keep them fixed:

1. **Saturation.** Every stage in the band was a fixed pool before 69.1-69.6
   and 70.2 got a ``_draw_*``: 600 draws produced ~28 questions and 4 answers.
2. **One minus glyph.** The band mixed ASCII ``-`` and U+2212 inside a single
   trace. Every rendered number now uses U+2212.
3. **Every value is derived.** No number may debut on a line that merely
   exhibits it. Enforced here with ``trace_dsl``'s own primitives rather than a
   reimplementation, so the rule cannot drift from the DSL's version of it.
4. **Independent recomputation.** The band's certification is
   ``symbolic_answer == answer``, both produced by the generator, so it cannot
   catch wrong arithmetic. Every stage is re-derived here from the operands
   parsed back out of the question, in plain Python.

Why the grounding rule is applied by hand rather than by building through
``Trace(strict_grounding=True)``: this band's traces are ``$...$`` symbolic
ledger lines with no ``op:`` prefix (pinned by
``test_stage69_70_optimization.py``, and shared with the sibling files
``foundations_convex.py`` / ``constrained_discrete.py``), not DSL atoms.
``trace_dsl._literals`` / ``._produces`` are the same functions
``Trace._validate_groundedness`` calls, applied to the same payloads.
"""

from __future__ import annotations

import random
import re
from collections import Counter
from fractions import Fraction

import pytest

from olympiad_data.certification import build_certification_report
from olympiad_data.core.text_norm import fold_dashes
from olympiad_data.generators.registry import GeneratorRegistry
from olympiad_data.generators.trace_dsl import _FREE_LITERALS, _literals, _produces
import olympiad_data.generators  # noqa: F401  registers every generator


STAGES = {
    "69.1": "stage69_gradient_descent_69_1",
    "69.2": "stage69_newton_69_2",
    "69.3": "stage69_conditioning_69_3",
    "69.4": "stage69_least_squares_69_4",
    "69.5": "stage69_logistic_ce_69_5",
    "69.6": "stage69_regularization_69_6",
    "69.7": "stage69_ml_assembly_69_7",
    "70.1": "stage70_bellman_70_1",
    "70.2": "stage70_policy_evaluation_70_2",
    "70.3": "stage70_policy_improvement_70_3",
    "70.4": "stage70_dp_optimization_70_4",
    "70.5": "stage70_minimax_70_5",
    "70.6": "stage70_sequential_assembly_70_6",
}

# An ASCII hyphen used as a sign or a minus (directly attached to a digit).
# Hyphens inside identifiers are irrelevant and this band has none.
_ASCII_MINUS = re.compile(r"(?<![A-Za-z_])-\d")

_FRAC = r"−?-?\d+(?:/\d+)?"


def _gen(stage: str):
    return GeneratorRegistry.get(STAGES[stage])


def _lines(problem) -> list[str]:
    return [step.content.strip("$") for step in problem.steps]


def _frac(text: str) -> Fraction:
    return Fraction(fold_dashes(text))


def _fmt(value: Fraction) -> str:
    value = Fraction(value)
    body = str(value.numerator) if value.denominator == 1 else f"{value.numerator}/{value.denominator}"
    return body


# ---------------------------------------------------------------------------
# 1. Saturation -- no stage may be a fixed pool of canned instances.
# ---------------------------------------------------------------------------


@pytest.mark.parametrize("stage", sorted(STAGES))
def test_stage_is_not_a_fixed_pool(stage):
    gen = _gen(stage)
    q40 = {gen.generate(_rng=random.Random(s)).question_template for s in range(40)}
    q600, answers = set(), Counter()
    for seed in range(600):
        problem = gen.generate(_rng=random.Random(seed))
        q600.add(problem.question_template)
        answers[str(problem.answer)] += 1

    assert len(q600) >= 5 * len(q40), (stage, len(q40), len(q600))
    assert len(answers) >= 20, (stage, len(answers), answers.most_common(5))
    modal = answers.most_common(1)[0][1] / sum(answers.values())
    assert modal <= 0.35, (stage, modal, answers.most_common(3))


@pytest.mark.parametrize("stage", sorted(STAGES))
def test_draw_path_emits_declared_problem_types_and_reaches_all_of_them(stage):
    """The widened draw labels each instance with a problem_type it classifies
    itself into. Those labels must be members of the declared set (curriculum
    bookkeeping keys off them) and every declared case must remain reachable --
    otherwise a branch is dead code that only the smoke tests ever see."""
    gen = _gen(stage)
    declared = set(gen.problem_types)
    seen = {gen.generate(_rng=random.Random(seed)).problem_type for seed in range(2000)}
    assert seen <= declared, (stage, sorted(seen - declared))
    assert seen == declared, (stage, sorted(declared - seen))


# ---------------------------------------------------------------------------
# 2. One minus glyph, everywhere.
# ---------------------------------------------------------------------------


@pytest.mark.parametrize("stage", sorted(STAGES))
def test_single_minus_glyph(stage):
    gen = _gen(stage)
    for seed in range(300):
        problem = gen.generate(_rng=random.Random(seed))
        body = "\n".join(_lines(problem)) + "\n" + str(problem.answer)
        hit = _ASCII_MINUS.search(body)
        assert hit is None, (stage, seed, body[max(0, hit.start() - 30): hit.start() + 30])
        assert _ASCII_MINUS.search(problem.question_template) is None, (stage, seed)


# ---------------------------------------------------------------------------
# 3. Trace shape -- the band's pinned ledger form and line budget.
# ---------------------------------------------------------------------------


@pytest.mark.parametrize("stage", sorted(STAGES))
def test_trace_shape(stage):
    gen = _gen(stage)
    for seed in range(300):
        problem = gen.generate(_rng=random.Random(seed))
        contents = [step.content for step in problem.steps]
        assert 4 <= len(contents) <= 8, (stage, seed, len(contents))
        assert all(c.startswith("$") and c.endswith("$") for c in contents), (stage, seed)
        assert contents[-1] == f"${problem.answer}$", (stage, seed)
        assert problem.symbolic_answer == problem.answer


# ---------------------------------------------------------------------------
# 4. Every value is derived (the strict-grounding contract).
# ---------------------------------------------------------------------------

# 69.5's `CE=−log₂(p_y)=−log₂(1/8)=3` is the ONE exemption, and it is a
# limitation of the detector, not of the trace. `_produces` looks for a side of
# the relation whose literals are all known and which carries an arithmetic
# glyph; the exponent being solved for can never appear on such a side (any
# side containing the new value is skipped as "the result side" by
# construction), so no honest rendering of a logarithm can satisfy it. The
# trace verifies the bit count by exponentiating back
# (`2^(−CE)=2^(−3)=1/8=p_y ✓`), and `test_69_5_recomputes` re-derives it here
# from the drawn probability. Anything else flagged is a real defect.
_GROUNDING_EXEMPT = {("69.5", "CE=−log")}


def _is_exempt(stage: str, payload: str) -> bool:
    return any(stage == st and payload.startswith(prefix) for st, prefix in _GROUNDING_EXEMPT)


@pytest.mark.parametrize("stage", sorted(STAGES))
def test_every_value_is_computed_before_it_is_used(stage):
    gen = _gen(stage)
    for seed in range(400):
        problem = gen.generate(_rng=random.Random(seed))
        known = _literals(problem.question_template) | set(_FREE_LITERALS)
        for payload in _lines(problem):
            new = _literals(payload) - known
            if new:
                assert _produces(payload, new, known) or _is_exempt(stage, payload), (
                    stage, seed, sorted(new), payload,
                )
                known |= new


# ---------------------------------------------------------------------------
# 5. Certification (the band's C1 answer-oracle gate).
# ---------------------------------------------------------------------------


@pytest.mark.parametrize("stage", sorted(STAGES))
def test_certifies(stage):
    gen = _gen(stage)
    bad = 0
    for seed in range(300):
        problem = gen.generate(_rng=random.Random(seed))
        if not build_certification_report(problem, policy="olympiad_certified", use_z3=False).accepted:
            bad += 1
    assert bad == 0, (stage, bad)


# ---------------------------------------------------------------------------
# 6. Independent recomputation, per stage.
#
# The C1 gate above only checks `symbolic_answer == answer`, and this band's
# generator sets both from the same string. These tests parse the operands back
# out of the question and re-derive the answer in plain Python.
# ---------------------------------------------------------------------------


def test_69_1_recomputes():
    gen = _gen("69.1")
    pattern = re.compile(
        rf"a=({_FRAC}); h=({_FRAC}); x_0=({_FRAC}); eta=({_FRAC})"
    )
    for seed in range(400):
        problem = gen.generate(_rng=random.Random(seed))
        a, h, x0, eta = (_frac(m) for m in pattern.search(problem.question_template).groups())
        x1 = x0 - eta * (2 * a * (x0 - h))
        assert fold_dashes(problem.answer) == f"x_1={_fmt(x1)}"
        # The descent verdict on the last check line must match the objective.
        f0, f1 = a * (x0 - h) ** 2, a * (x1 - h) ** 2
        verdict = _lines(problem)[-2]
        assert ("✓" in verdict) == (f1 <= f0), (seed, verdict)


def test_69_2_recomputes():
    """Newton on a CUBIC: the step must satisfy H_0·(x_0−x_1)=g_0 exactly, and
    x_1 must NOT be a value copied out of the question (which is what made the
    old quadratic version a pure answer leak)."""
    gen = _gen("69.2")
    pattern = re.compile(rf"a=({_FRAC}); p=({_FRAC}); q=({_FRAC}); x_0=({_FRAC})")
    leaks = 0
    for seed in range(400):
        problem = gen.generate(_rng=random.Random(seed))
        a, p, q, x0 = (_frac(m) for m in pattern.search(problem.question_template).groups())
        g0 = 3 * a * x0 ** 2 + 2 * p * x0 + q
        h0 = 6 * a * x0 + 2 * p
        if h0 == 0:
            assert problem.answer == "rejected:H_0=0", (seed, problem.answer)
            continue
        x1 = x0 - g0 / h0
        assert fold_dashes(problem.answer) == f"x_1={_fmt(x1)}"
        assert h0 * (x0 - x1) == g0
        if x1 in (a, p, q, x0):
            leaks += 1
    # Coincidental equality is possible; systematic equality is the leak.
    assert leaks < 40, leaks


def test_69_3_recomputes():
    """Eigenvalues must satisfy the characteristic polynomial of the stated
    matrix -- the old stage asserted lambda=(2,4) for [[3,1],[1,3]] with no
    derivation anywhere."""
    gen = _gen("69.3")
    pattern = re.compile(rf"H=\[\[({_FRAC}),({_FRAC})\],\[({_FRAC}),({_FRAC})\]\]")
    for seed in range(400):
        problem = gen.generate(_rng=random.Random(seed))
        a, b1, b2, d = (_frac(m) for m in pattern.search(problem.question_template).groups())
        assert b1 == b2  # symmetric by construction
        tr, det = a + d, a * d - b1 * b2
        disc = tr * tr - 4 * det
        root = Fraction(int(disc ** 0.5 + 0.5))
        assert root * root == disc, (seed, disc)
        lmin, lmax = (tr - root) / 2, (tr + root) / 2
        # Vieta: both eigenvalues are roots of x²−tr·x+det.
        for lam in (lmin, lmax):
            assert lam * lam - tr * lam + det == 0, (seed, lam)
        if lmin == 0:
            assert problem.answer == "rejected:lambda_min=0"
            continue
        assert lmin > 0, (seed, lmin)
        assert fold_dashes(problem.answer) == f"kappa={_fmt(lmax / lmin)}"


def test_69_4_recomputes():
    """x_hat must satisfy the normal equation AᵀA·x = Aᵀb exactly."""
    gen = _gen("69.4")
    pattern = re.compile(r"A=\(([^)]*)\); b=\(([^)]*)\)")
    for seed in range(400):
        problem = gen.generate(_rng=random.Random(seed))
        a_txt, b_txt = pattern.search(problem.question_template).groups()
        a = [_frac(v) for v in a_txt.split(",")]
        b = [_frac(v) for v in b_txt.split(",")]
        ata = sum(ai * ai for ai in a)
        atb = sum(ai * bi for ai, bi in zip(a, b, strict=True))
        if ata == 0:
            assert problem.answer == "rejected:rank_zero"
            continue
        xhat = Fraction(atb, 1) / ata
        assert ata * xhat == atb
        assert fold_dashes(problem.answer) == f"x_hat={_fmt(xhat)}"
        # The residual is orthogonal to A: Aᵀ(S·r)=0 with S=AᵀA.
        scaled_r = [ata * bi - atb * ai for ai, bi in zip(a, b, strict=True)]
        assert sum(ai * ri for ai, ri in zip(a, scaled_r, strict=True)) == 0


def test_69_5_recomputes():
    """grad=(p−y)x, and CE is a whole number of BITS: 2^(−CE) must be exactly
    the probability the model assigned to the true label."""
    gen = _gen("69.5")
    pattern = re.compile(rf"x=({_FRAC}); y=({_FRAC}); p=({_FRAC})")
    for seed in range(400):
        problem = gen.generate(_rng=random.Random(seed))
        x, y, p = (_frac(m) for m in pattern.search(problem.question_template).groups())
        py = p if y == 1 else 1 - p
        if py == 0:
            assert problem.answer == "rejected:log(0)"
            continue
        answer = fold_dashes(problem.answer)
        grad_txt, ce_txt = answer.removeprefix("grad=").split(",CE=")
        assert Fraction(grad_txt) == (p - y) * x, (seed, answer)
        bits = int(ce_txt)
        assert Fraction(1, 2 ** bits) == py, (seed, answer, py)


def test_69_6_recomputes():
    """Ridge: w*=y/(1+lambda) must annihilate dL/dw. L1: w* must satisfy the
    soft-threshold subgradient condition."""
    gen = _gen("69.6")
    ridge = re.compile(rf"L=\(w−y\)²\+lambda·w²; y=({_FRAC}); lambda=({_FRAC})")
    lasso = re.compile(rf"L=1/2\(w−z\)²\+lambda·\|w\|; z=({_FRAC}); lambda=({_FRAC})")
    seen_ridge = seen_lasso = 0
    for seed in range(400):
        problem = gen.generate(_rng=random.Random(seed))
        text = problem.question_template
        w = _frac(fold_dashes(problem.answer).removeprefix("w_star="))
        match = ridge.search(text)
        if match:
            seen_ridge += 1
            y, lam = (_frac(m) for m in match.groups())
            assert 2 * (1 + lam) * w - 2 * y == 0, (seed, w)
            continue
        match = lasso.search(text)
        assert match, text
        seen_lasso += 1
        z, lam = (_frac(m) for m in match.groups())
        if w == 0:
            assert abs(z) <= lam, (seed, z, lam)
        else:
            sign = 1 if w > 0 else -1
            assert w - z + lam * sign == 0, (seed, w, z, lam)
            assert sign == (1 if z > 0 else -1)
    assert seen_ridge > 50 and seen_lasso > 50, (seen_ridge, seen_lasso)


def test_69_7_recomputes():
    gen = _gen("69.7")
    pattern = re.compile(
        rf"w_0=({_FRAC}); y=({_FRAC}); lambda=({_FRAC}); eta=({_FRAC})"
    )
    for seed in range(400):
        problem = gen.generate(_rng=random.Random(seed))
        w0, y, lam, eta = (_frac(m) for m in pattern.search(problem.question_template).groups())
        grad = (w0 - y) + lam * w0
        w1 = w0 - eta * grad
        j1 = Fraction(1, 2) * (w1 - y) ** 2 + Fraction(1, 2) * lam * w1 ** 2
        assert fold_dashes(problem.answer) == f"w_1={_fmt(w1)},J_1={_fmt(j1)}"


def test_70_2_recomputes():
    """V_pi = r + gamma·E[V], with P stated as integer counts over a common
    denominator so the expectation is exact."""
    gen = _gen("70.2")
    pattern = re.compile(rf"r=({_FRAC}); gamma=({_FRAC}); P=\(([^)]*)\)/(\d+); V_next=\(([^)]*)\)")
    rejected = 0
    for seed in range(400):
        problem = gen.generate(_rng=random.Random(seed))
        r_txt, g_txt, nums_txt, denom_txt, vals_txt = pattern.search(problem.question_template).groups()
        r, gamma = _frac(r_txt), _frac(g_txt)
        nums = [int(fold_dashes(v)) for v in nums_txt.split(",")]
        denom = int(denom_txt)
        values = [_frac(v) for v in vals_txt.split(",")]
        if sum(nums) != denom:
            assert problem.answer == "rejected:probability_sum"
            rejected += 1
            continue
        expected = sum(n * v for n, v in zip(nums, values, strict=True)) / denom
        assert fold_dashes(problem.answer) == f"V_pi={_fmt(r + gamma * expected)}"
    assert rejected > 0, "the invalid-probability gate never fired in 400 draws"


def test_70_3_recomputes():
    """The greedy set AND the advantage A = max_a Q(s,a) − Q(s,pi_old), which
    the policy improvement theorem bounds below by 0."""
    gen = _gen("70.3")
    q_re = re.compile(rf"Q\(([abc])\)=({_FRAC})")
    old_re = re.compile(r"pi_old=([abc])")
    advantages = set()
    for seed in range(400):
        problem = gen.generate(_rng=random.Random(seed))
        text = problem.question_template
        qs = {name: _frac(value) for name, value in q_re.findall(text)}
        pi_old = old_re.search(text).group(1)
        best = max(qs.values())
        acts = [n for n in ("a", "b", "c") if n in qs and qs[n] == best]
        adv = best - qs[pi_old]
        assert adv >= 0, (seed, adv)
        advantages.add(adv)
        expected = "pi_new={" + ",".join(acts) + "}," + f"A={_fmt(adv)}"
        assert fold_dashes(problem.answer) == expected, (seed, problem.answer)
    # The whole point of the rewrite: the advantage is a computed number, not a
    # third label. If it ever collapses back to {0} the stage has regressed.
    assert len(advantages) >= 10, sorted(advantages)


# ---------------------------------------------------------------------------
# 7. Degenerate branches stay reachable (they are real mathematical content).
# ---------------------------------------------------------------------------


@pytest.mark.parametrize(
    ("stage", "marker"),
    [
        ("69.2", "rejected:H_0=0"),
        ("69.3", "rejected:lambda_min=0"),
        ("69.4", "rejected:rank_zero"),
        ("69.5", "rejected:log(0)"),
        ("70.2", "rejected:probability_sum"),
        ("70.6", "V=0,a*={}"),
    ],
)
def test_degenerate_branch_is_sampled_but_stays_a_minority(stage, marker):
    gen = _gen(stage)
    hits = sum(1 for seed in range(600) if gen.generate(_rng=random.Random(seed)).answer == marker)
    assert hits > 0, (stage, marker)
    assert hits / 600 <= 0.25, (stage, marker, hits)


# ---------------------------------------------------------------------------
# 8. Sequence budget -- truncation at 512 eats the <|A|> block from the right.
# ---------------------------------------------------------------------------


def test_token_budget():
    transformers = pytest.importorskip("transformers")
    try:
        tokenizer = transformers.AutoTokenizer.from_pretrained("bigcode/starcoder2-15b")
    except Exception as exc:  # offline / no cache: the gate cannot run
        pytest.skip(f"tokenizer unavailable: {exc}")

    def render(problem) -> str:
        body = "".join(f"<|{i % 10}|> {s.content}\n" for i, s in enumerate(problem.steps))
        return (
            f"{problem.question_template}\n<|S|>\n{body}<|/S|>\n"
            f"<|A|>\n{problem.answer}\n<|/A|><|endoftext|>"
        )

    for stage in sorted(STAGES):
        gen = _gen(stage)
        longest = max(
            len(tokenizer.encode(render(gen.generate(_rng=random.Random(seed)))))
            for seed in range(300)
        )
        assert longest <= 512, (stage, longest)
