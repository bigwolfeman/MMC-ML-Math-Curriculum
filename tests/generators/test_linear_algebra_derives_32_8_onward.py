"""Bands 32.8-33.15 must DERIVE every value they answer with.

The maintainer reopened this strand on 2026-07-25 by backtracking training to stage 32.8,
which lifted the frontier freeze at and above that point. The 2026-07-25 audit
replayed each stage's emitted trace through the strict groundedness rule and
found values arriving from nowhere on a large fraction of draws:

    33.13  100%   `(s−1/2)(s−3/2)=0` -- both roots by factorisation fiat
    33.6    85%   two full matrix products shown as four bare vectors, and
                  `det(P)` asserted inside the gate that depends on it
    33.12   80%   `L_eig tr=0,det=−4→λ=−2,2` -- trace, determinant and BOTH
                  eigenvalues behind one arrow
    32.8    44%   the adjugate swap, two sign flips, four divisions and up to
                  four reductions collapsed into a single `rw:` line
    33.14   41%   `det=3/4` asserted with no a·d−b·c anywhere
    33.5    28%   `check: Av−λv=[0,4] ✗` printed without subtracting
    33.4    21%   roots by fiat again, plus `λ²−4λ+−12` and `(λ−−2)`

Each is now built with ``strict_grounding=True``, so the DSL itself rejects a
regression at generation time. These tests cover what the gate cannot see: that
the checks can actually FAIL, that a value is not merely present but produced by
the operation the stage teaches, and that the answer space has not collapsed.

Every assertion here was mutation-tested against the restored defect.
"""
from __future__ import annotations

import random
import re

import pytest

import olympiad_data.generators  # noqa: F401  registers every generator
from olympiad_data.certification import build_certification_report
from olympiad_data.generators.registry import GeneratorRegistry

DRAWS = 400

# Stages reopened and rebuilt on 2026-07-25. 32.11 and 33.15 were fixed earlier
# in the same session and are covered by test_linear_algebra_derivable.py.
REBUILT = (
    "32.5", "32.6", "32.8", "32.9", "32.12", "33.1", "33.2", "33.3", "33.4",
    "33.5", "33.6", "33.7", "33.8", "33.9", "33.12", "33.13", "33.14",
)

# An ASCII hyphen used as a sign or minus. The trace DSL and the answer strings
# both emit U+2212; a question that emits `-` teaches a translation carrying no
# mathematical content, on the load-bearing path to the answer.
ASCII_MINUS = re.compile(r"(?<![A-Za-z_])-\d")

# `a·−b`, `a+−b`, `a−−b`: a sign fused onto an operator. Real mathematics never
# writes these, and the model has to learn a parse that carries no content.
FUSED_SIGN = re.compile(r"[·+−\-]\s*[−-]\d")
# A negative or fractional operand squared without brackets: `−3²` reads as
# −(3²) and `3/2²` as 3/(2²).
BAD_SQUARE = re.compile(r"(?<![(\d])[−-]\d+²|\d/\d+²")


def _generator(stage: str):
    names = GeneratorRegistry.for_stage(stage, instantiate=False)
    assert names, f"{stage} has no registered generator"
    return GeneratorRegistry.get(names[0])


def _traces(stage: str, draws: int = DRAWS):
    gen = _generator(stage)
    for seed in range(draws):
        problem = gen.generate(_rng=random.Random(seed))
        yield seed, problem, [step.content for step in problem.steps]


# --------------------------------------------------------------------------
# Band-wide invariants
# --------------------------------------------------------------------------

@pytest.mark.parametrize("stage", REBUILT)
def test_strict_grounding_is_enabled_and_holds(stage):
    """Every draw must BUILD.

    These builders pass ``strict_grounding=True``, so a value introduced without
    a computation raises at generation time. Restoring any of the magic jumps
    listed in the module docstring makes this test raise TraceError, which is
    exactly how it was mutation-tested.
    """
    gen = _generator(stage)
    for seed in range(DRAWS):
        gen.generate(_rng=random.Random(seed))


@pytest.mark.parametrize("stage", REBUILT)
def test_no_fused_signs(stage):
    for seed, _problem, lines in _traces(stage, draws=200):
        for line in lines:
            if line.startswith(("given:", "answer:")):
                continue  # vector literals legitimately hold negative entries
            assert not FUSED_SIGN.search(line), (
                f"{stage} seed {seed}: sign fused onto an operator: {line!r}"
            )


@pytest.mark.parametrize("stage", REBUILT)
def test_no_unbracketed_negative_or_fractional_square(stage):
    for seed, _problem, lines in _traces(stage, draws=200):
        for line in lines:
            assert not BAD_SQUARE.search(line), (
                f"{stage} seed {seed}: exponent binds the wrong operand: {line!r}"
            )


@pytest.mark.parametrize("stage", REBUILT)
def test_still_certifies(stage):
    gen = _generator(stage)
    for seed in range(150):
        problem = gen.generate(_rng=random.Random(seed))
        report = build_certification_report(
            problem, policy="olympiad_certified", use_z3=False
        )
        assert report.accepted, (stage, seed, report.achieved_level)


# --------------------------------------------------------------------------
# 32.8 -- the inverse, and a check that covers all four entries
# --------------------------------------------------------------------------

def test_inverse_shows_one_division_per_entry():
    """Four entries, four divisions. The old trace had one `rw:` for all of it."""
    for seed, _problem, lines in _traces("32.8", draws=200):
        joined = "\n".join(lines)
        if "singular" in joined:
            continue
        for i in (0, 1):
            for j in (0, 1):
                assert re.search(rf"A⁻¹\[{i}\]\[{j}\]=[^=]*÷[^=]*=", joined), (
                    f"seed {seed}: A⁻¹[{i}][{j}] is not divided out:\n{joined}"
                )


def test_inverse_adjugate_shows_both_sign_flips():
    """`adj(A)=[[d,−b],[−c,a]]` with the values substituted, then evaluated."""
    for seed, _problem, lines in _traces("32.8", draws=200):
        joined = "\n".join(lines)
        if "singular" in joined:
            continue
        adj = next((ln for ln in lines if ln.startswith("rw: adj(A)=")), None)
        assert adj is not None, f"seed {seed}: no adjugate line:\n{joined}"
        # Two `=` means substituted form THEN result, not a bare result.
        assert adj.count("=") >= 2, f"seed {seed}: adjugate not evaluated: {adj!r}"


def test_inverse_check_touches_every_answer_entry():
    """The old `check:` read A⁻¹[0][0] alone, so a wrong A⁻¹[1][1] always passed.

    Both diagonal entries of A·A⁻¹ are now multiplied out, and between them they
    consume all four entries of the inverse.
    """
    for seed, problem, lines in _traces("32.8", draws=200):
        check = next((ln for ln in lines if ln.startswith("check:")), None)
        assert check is not None, seed
        if "dependent" in check:
            continue  # singular lane verifies the row dependency instead
        entries = re.findall(r"−?\d+/\d+|−?\d+", str(problem.answer))
        missing = [e for e in entries if e not in check]
        assert not missing, (
            f"seed {seed}: check ignores answer entries {missing}: {check!r}"
        )


def test_inverse_singular_lane_derives_its_multiplier():
    """`R2=k·R1` needs k, and k is not in the question -- it must be divided out."""
    gen = _generator("32.8")
    for seed in range(150):
        problem = gen.generate(problem_type="edge", _rng=random.Random(seed))
        lines = [s.content for s in problem.steps]
        assert problem.answer == "rejected:singular_matrix"
        assert any(re.match(r"eval: k=.*÷.*=", ln) for ln in lines), (
            f"seed {seed}: k asserted rather than computed:\n" + "\n".join(lines)
        )


# --------------------------------------------------------------------------
# 33.4 / 33.13 / 33.14 -- roots must come from the discriminant
# --------------------------------------------------------------------------

@pytest.mark.parametrize("stage,var", [("33.4", "λ"), ("33.14", "s")])
def test_eigenvalues_come_from_the_quadratic_formula(stage, var):
    """Both roots divided out of (tr ± √Δ), never delivered by factoring."""
    for seed, problem, lines in _traces(stage, draws=200):
        joined = "\n".join(lines)
        assert re.search(r"Δ=.*=", joined), f"seed {seed}: no discriminant:\n{joined}"
        assert re.search(r"√", joined), f"seed {seed}: no root taken:\n{joined}"
        for sub in ("₁", "₂"):
            assert re.search(rf"{var}{sub}=\(.*\)÷2=", joined), (
                f"seed {seed}: {var}{sub} not divided out:\n{joined}"
            )
        # The factored form was the magic jump; it must not have come back.
        assert f"({var}−" not in joined.replace(f"({var}−√", ""), (
            f"seed {seed}: roots delivered by factorisation:\n{joined}"
        )


def test_symmetric_eigenvalues_solve_both_branches_of_the_pm():
    """`1−s=±r` has two solutions; both must be worked, not factored."""
    for seed, _problem, lines in _traces("33.13", draws=200):
        joined = "\n".join(lines)
        assert re.search(r"s₁=1−.*=", joined), f"seed {seed}:\n{joined}"
        assert re.search(r"s₂=1\+.*=", joined), f"seed {seed}:\n{joined}"


def test_symmetric_eigenvalues_check_is_not_the_trace():
    """`l1+l2=2` holds for EVERY draw -- a correlation matrix always has trace 2.

    The check must test the determinant, which does depend on r.
    """
    for seed, _problem, lines in _traces("33.13", draws=120):
        check = next(ln for ln in lines if ln.startswith("check:"))
        assert "·" in check, f"seed {seed}: check does not multiply: {check!r}"
        assert "+" not in check.split("=")[0], (
            f"seed {seed}: check still leans on the constant trace: {check!r}"
        )


def test_symmetric_eigenvalue_answers_are_not_a_short_list():
    """The old denominator pool {2,4,5,8,10} yielded 15 answers in total."""
    answers = {str(p.answer) for _s, p, _l in _traces("33.13", draws=600)}
    assert len(answers) >= 40, len(answers)


# --------------------------------------------------------------------------
# 33.6 -- the two matrix products, and det(P)
# --------------------------------------------------------------------------

def test_diagonalization_multiplies_out_both_products():
    for seed, _problem, lines in _traces("33.6", draws=200):
        joined = "\n".join(lines)
        for label in ("AP c1", "AP c2", "PD c1", "PD c2"):
            line = next((ln for ln in lines if label in ln), None)
            assert line is not None, f"seed {seed}: no {label}:\n{joined}"
            assert "·" in line, f"seed {seed}: {label} asserted: {line!r}"


def test_diagonalization_computes_the_determinant_it_gates_on():
    for seed, _problem, lines in _traces("33.6", draws=200):
        det_line = next((ln for ln in lines if ln.startswith("eval: det(P)=")), None)
        assert det_line is not None and "·" in det_line, (
            f"seed {seed}: det(P) asserted: {det_line!r}"
        )


def test_diagonalization_check_covers_all_four_entries():
    """AP−PD entry by entry; the old check compared column 1 alone."""
    for seed, _problem, lines in _traces("33.6", draws=200):
        check = next(ln for ln in lines if ln.startswith("check:"))
        assert check.count("−") >= 4, f"seed {seed}: too few differences: {check!r}"


def test_diagonalization_reaches_both_verdicts():
    answers = {str(p.answer) for _s, p, _l in _traces("33.6", draws=200)}
    assert {a.split(",", 1)[0] for a in answers} == {"yes", "no"}
    assert len(answers) >= 50, len(answers)


# --------------------------------------------------------------------------
# Checks that used to be constant strings must now vary with the data
# --------------------------------------------------------------------------

@pytest.mark.parametrize("stage", ["33.7", "33.8", "33.5", "33.1", "33.2", "32.9"])
def test_check_line_is_not_a_constant_string(stage):
    """A check identical across every draw cannot distinguish right from wrong.

    33.7 shipped `check: (v−proj)·u=0 ✓` and 33.8 shipped `check: u1·u2=0 ✓` --
    both true of the correct answer, both written identically for a wrong one.
    """
    checks = {
        next(ln for ln in lines if ln.startswith("check:"))
        for _s, _p, lines in _traces(stage, draws=200)
    }
    assert len(checks) >= 20, (stage, len(checks), sorted(checks)[:3])


def test_gram_schmidt_computes_its_own_dot_product():
    """`u1·u1=26` was asserted, though sibling 33.7 computes that same quantity."""
    for seed, _problem, lines in _traces("33.8", draws=200):
        line = next(ln for ln in lines if ln.startswith("eval: u1·u1="))
        assert "·" in line.split("=", 1)[1], f"seed {seed}: asserted: {line!r}"


@pytest.mark.parametrize("stage", ["33.7", "33.8"])
def test_projection_coefficient_is_divided_before_it_is_used(stage):
    """The reduction and the scalar multiplications were fused into one `=`."""
    for seed, _problem, lines in _traces(stage, draws=200):
        assert any(re.match(r"eval: c=.*÷.*=", ln) for ln in lines), (
            f"{stage} seed {seed}: no division step:\n" + "\n".join(lines)
        )


def test_least_squares_rewrite_is_not_a_no_op():
    """`rw: x̂=25/26=25/26` performed nothing and taught that `rw:` may be idle."""
    for seed, _problem, lines in _traces("33.9", draws=200):
        for line in lines:
            sides = line.split(": ", 1)[-1].split("=")
            assert len(set(s.strip() for s in sides)) == len(sides) or "✓" in line, (
                f"seed {seed}: line restates itself: {line!r}"
            )


# --------------------------------------------------------------------------
# 32.9 -- rank from the data, and a nullity witness rather than a tautology
# --------------------------------------------------------------------------

def test_rank_nullity_computes_the_minors_that_decide_the_rank():
    for seed, _problem, lines in _traces("32.9", draws=200):
        joined = "\n".join(lines)
        for label in ("m₀₁", "m₀₂", "m₁₂"):
            line = next((ln for ln in lines if ln.startswith(f"eval: {label}=")), None)
            assert line is not None and "·" in line, (
                f"seed {seed}: {label} not computed:\n{joined}"
            )
        assert "rref pivots" not in joined, (
            f"seed {seed}: rank still rests on an asserted reduction:\n{joined}"
        )


def test_rank_nullity_check_is_not_the_definition_it_restates():
    """`rank+nullity=3` holds by construction: nullity was DEFINED as 3−rank."""
    for seed, _problem, lines in _traces("32.9", draws=200):
        check = next(ln for ln in lines if ln.startswith("check:"))
        assert "rank+nullity" not in check, f"seed {seed}: tautology: {check!r}"


def test_rank_nullity_reaches_all_three_rank_classes():
    answers = {str(p.answer) for _s, p, _l in _traces("32.9", draws=600)}
    assert answers == {
        "rank=0,nullity=3", "rank=1,nullity=2", "rank=2,nullity=1",
    }, answers


# --------------------------------------------------------------------------
# Assemblies -- every leaf computed before it is claimed
# --------------------------------------------------------------------------

def test_assembly_leaves_are_derived_not_asserted():
    """`lemma: L_rank rank=1` and `L_eig tr=..,det=..→λ=..,..` stated results."""
    for seed, _problem, lines in _traces("32.12", draws=200):
        rank_lemma = next(ln for ln in lines if ln.startswith("lemma: L_rank"))
        assert "→" in rank_lemma and "det=" in rank_lemma, (
            f"seed {seed}: rank does not follow from the determinant: {rank_lemma!r}"
        )
    for seed, _problem, lines in _traces("33.12", draws=200):
        joined = "\n".join(lines)
        assert re.search(r"eval: tr=.*[+−].*=", joined), f"seed {seed}:\n{joined}"
        assert re.search(r"eval: det=.*·.*=", joined), f"seed {seed}:\n{joined}"
        assert re.search(r"eval: Δ=.*=", joined), f"seed {seed}:\n{joined}"
        for sub in ("₁", "₂"):
            assert re.search(rf"eval: λ{sub}=\(.*\)÷2=", joined), (
                f"seed {seed}: λ{sub} not divided out:\n{joined}"
            )
        eig_lemma = next(ln for ln in lines if ln.startswith("lemma: L_eig"))
        assert "→" not in eig_lemma, (
            f"seed {seed}: eigenvalues still hidden behind an arrow: {eig_lemma!r}"
        )


# --------------------------------------------------------------------------
# 32.5 -- the question's own glyphs, and both equations checked
# --------------------------------------------------------------------------

def test_linear_system_question_uses_one_minus_glyph():
    """97% of draws rendered `-6x+-5y=-1` one line before `det=[−6·−1−−5·−5]`.

    The coefficients reach the model ONLY through the question, so an ASCII
    hyphen there is a translation the model must learn on the path to the
    answer -- and `+-5y` is not something anyone writes.
    """
    gen = _generator("32.5")
    for seed in range(400):
        for problem_type in (None, "edge"):
            problem = gen.generate(problem_type=problem_type, _rng=random.Random(seed))
            assert not ASCII_MINUS.search(problem.question_template), (
                f"seed {seed}: ASCII minus in the question: "
                f"{problem.question_template!r}"
            )
            assert "+−" not in problem.question_template, (
                f"seed {seed}: sign fused onto a plus: {problem.question_template!r}"
            )


def test_linear_system_check_verifies_both_equations():
    """A pair satisfying ONE equation of a 2x2 system is not its solution.

    The old check multiplied out the first equation only, so a wrong y that
    traded off against a wrong x passed every time.
    """
    for seed, problem, lines in _traces("32.5", draws=200):
        if str(problem.answer).startswith("rejected:"):
            continue
        check = next(ln for ln in lines if ln.startswith("check:"))
        # Two verified equations => two ticks and two independent products.
        assert check.count("✓") == 2, f"seed {seed}: only one equation: {check!r}"


def test_linear_system_edge_lanes_derive_their_multiplier():
    """`row2=k·row1` cited a k no line produced, under both rejections."""
    gen = _generator("32.5")
    seen = set()
    for seed in range(400):
        problem = gen.generate(problem_type="edge", _rng=random.Random(seed))
        lines = [s.content for s in problem.steps]
        seen.add(str(problem.answer))
        assert any(re.match(r"eval: k=.*÷.*=", ln) for ln in lines), (
            f"seed {seed}: k asserted:\n" + "\n".join(lines)
        )
    assert seen == {"rejected:nonunique_system", "rejected:inconsistent_system"}, seen


def test_linear_system_inconsistent_lane_evaluates_its_residual():
    """`0=f−k·e≠0` stopped short of a value, so the verdict rested on nothing."""
    gen = _generator("32.5")
    checked = 0
    for seed in range(400):
        problem = gen.generate(problem_type="edge", _rng=random.Random(seed))
        if problem.answer != "rejected:inconsistent_system":
            continue
        checked += 1
        lines = [s.content for s in problem.steps]
        assert any(re.match(r"eval: r=.*−.*=", ln) for ln in lines), (
            f"seed {seed}: residual never evaluated:\n" + "\n".join(lines)
        )
    assert checked > 30, checked


# --------------------------------------------------------------------------
# 32.6 -- the elimination, which is the only thing the stage teaches
# --------------------------------------------------------------------------

def test_row_reduction_does_not_assert_its_result():
    """`eval: rref=[[1,−1/2],[0,0]]` WAS the whole reduction, with nothing
    producing it, and `check: pivots=(0,1) ✓` restated that assertion."""
    for seed, _problem, lines in _traces("32.6", draws=300):
        joined = "\n".join(lines)
        assert not any(ln.startswith("eval: rref=") for ln in lines), (
            f"seed {seed}: rref asserted as an eval:\n{joined}"
        )
        assert "pivots=" not in joined, (
            f"seed {seed}: check restates the assertion:\n{joined}"
        )


def test_row_reduction_shows_every_row_operation():
    """Multiplier, elimination and pivot normalization each get their own step."""
    for seed, _problem, lines in _traces("32.6", draws=300):
        joined = "\n".join(lines)
        assert re.search(r"eval: k=.*÷.*=", joined), f"seed {seed}:\n{joined}"
        assert re.search(r"eval: R2←R2−.*·R1=\[.*\]=\[0,", joined), f"seed {seed}:\n{joined}"
        assert re.search(r"eval: R1←R1÷.*=\[.*÷.*\]=\[1,", joined), f"seed {seed}:\n{joined}"


def test_row_reduction_reaches_both_rank_classes():
    answers = {str(p.answer) for _s, p, _l in _traces("32.6", draws=400)}
    assert "[[1,0],[0,1]]" in answers, "full-rank lane missing"
    assert len(answers) >= 20, len(answers)
