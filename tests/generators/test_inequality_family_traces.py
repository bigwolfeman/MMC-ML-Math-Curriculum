"""Stages 5.6 / 6.9 / 6.10 / 6.11: every trace line must follow from the QUESTION.

An answer-only check cannot see any of the defects this file exists for, and
that is the whole point. All four stages certified clean and shipped correct
answers while their derivations said something else:

* **5.6 `ineq_div_pos` produced a WRONG ANSWER on 100% of draws.** It built
  `x/a <= a*x` (true bound `a^2*x`) while a separate block assumed the bound was
  always `x`: `\\frac{x}{2} \\leq 8` was answered `x \\leq 4` instead of `x \\leq 16`.
  Nothing caught it because nothing ever solved the question independently.
* **5.6 rendered the ANSWER as trace line 0** -- `Solve for $x$: $< 8$`, the
  relation glyph followed by the solution, with the problem itself absent. At
  10-15x answer weighting, on 100% of draws.
* **6.11 derived the wrong interval on 86% of draws** (`-c+b` instead of
  `-c-b < x < c-b`) and then jumped to the correct answer, so the only way to fit
  both the derivation and the answer was to ignore the derivation. It also
  emitted `$= $-2 < x < 10$$` -- nested `$` -- in 200/200 sampled traces.
* **6.10 rendered `x + -3`** and said the same thing on three consecutive lines.

The lesson recorded in CLAUDE.md is *"certification proves the answer is right,
not that the trace derives it."* So this gate independently SOLVES each question
and compares against every line, rather than trusting `trace_final == answer`.
"""
from __future__ import annotations

import random
import re
from fractions import Fraction

import pytest

import olympiad_data.generators  # noqa: F401  registers every generator
from olympiad_data.generators.registry import GeneratorRegistry

DRAWS = 600

# The canonical trace glyph. `.answer` deliberately stays ASCII (the grader folds
# dash variants in core/text_norm.fold_dashes); the TRACE must not mix the two.
MINUS = "\u2212"


def _gen(stage: str):
    return GeneratorRegistry.get(list(GeneratorRegistry._by_stage[stage])[0])


def _draw(stage: str, draws: int = DRAWS):
    generator = _gen(stage)
    return [generator.generate(_rng=random.Random(seed)) for seed in range(draws)]


def _question_math(problem) -> str:
    """The `$...$` payload of the question template, without the slot marker."""
    match = re.search(r"\$(.+?)\$", problem.question_template)
    assert match, f"no math span in question: {problem.question_template!r}"
    return match.group(1)


# --------------------------------------------------------------------------
# 5.6 -- linear inequalities
# --------------------------------------------------------------------------

def _solve_linear(expr: str) -> tuple[str, Fraction]:
    """Independently solve `lhs REL rhs` for x. Returns (relation, bound)."""
    for relation in ("\\leq", "\\geq", "<", ">"):
        if relation in expr:
            lhs, rhs = expr.split(relation)
            break
    else:  # pragma: no cover
        raise AssertionError(f"no relation in {expr!r}")
    lhs, rhs = lhs.strip(), Fraction(rhs.strip())

    frac = re.fullmatch(r"\\frac\{x\}\{(\d+)\}", lhs)
    if frac:                                    # x/a REL c   ->   x REL a*c
        return relation, rhs * int(frac.group(1))
    add = re.fullmatch(r"x \+ (\d+)", lhs)
    if add:                                     # x + k REL c ->   x REL c-k
        return relation, rhs - int(add.group(1))
    sub = re.fullmatch(r"x - (\d+)", lhs)
    if sub:                                     # x - k REL c ->   x REL c+k
        return relation, rhs + int(sub.group(1))
    mul = re.fullmatch(r"(\d+)x", lhs)
    if mul:                                     # a*x REL c   ->   x REL c/a
        return relation, rhs / int(mul.group(1))
    raise AssertionError(f"unparsed lhs {lhs!r}")


def test_5_6_answer_is_the_true_solution() -> None:
    """The defect that shipped a wrong answer on a quarter of the stage."""
    wrong = []
    for problem in _draw("5.6"):
        relation, bound = _solve_linear(_question_math(problem))
        expected = f"x {relation} {bound}"
        if problem.answer != expected:
            wrong.append((problem.question_template, problem.answer, expected))
    assert not wrong, (
        f"{len(wrong)} of {DRAWS} draws answer their own question incorrectly. "
        f"First three: {wrong[:3]}"
    )


def test_5_6_does_not_open_on_the_answer() -> None:
    """Trace line 0 must restate the PROBLEM, not the solution."""
    for problem in _draw("5.6", draws=200):
        setup = problem.steps[0].content
        bound = str(_solve_linear(_question_math(problem))[1])
        # The setup line must contain the question's own left-hand side...
        assert "x" in setup and problem.steps[0].operation == "setup", setup
        # ...and must not be the bare relation-plus-answer fragment it used to be.
        assert not re.fullmatch(r"Solve for \$x\$: \$[^0-9]*" + re.escape(bound) + r"\$", setup), (
            f"5.6 trace opens on its own answer: {setup!r}"
        )
        assert "Solve for" not in setup, (
            f"5.6 trace line 0 is prose, not the restated inequality: {setup!r}"
        )


# --------------------------------------------------------------------------
# 6.11 -- absolute-value inequalities
# --------------------------------------------------------------------------

def test_6_11_derives_the_correct_interval() -> None:
    """`|x - m| REL c` has boundaries m∓c. Check the ANSWER and the last line."""
    bad_answer, bad_trace = [], []
    for problem in _draw("6.11"):
        match = re.fullmatch(r"\|x(?: - (\d+))?\| ([<>]) (\d+)", _question_math(problem))
        assert match, _question_math(problem)
        mid = int(match.group(1) or 0)
        relation, radius = match.group(2), int(match.group(3))
        low, high = mid - radius, mid + radius

        expected = (f"{low} < x < {high}" if relation == "<"
                    else f"x < {low} \\text{{ or }} x > {high}")
        if problem.answer != expected:
            bad_answer.append((problem.question_template, problem.answer, expected))

        # The final derivation line must agree with the answer, in trace notation.
        result = [s for s in problem.steps if s.operation == "result"]
        line = (result[-1] if result else problem.steps[-2]).content
        if str(low).replace("-", MINUS) not in line or str(high).replace("-", MINUS) not in line:
            bad_trace.append((problem.question_template, line, expected))

    assert not bad_answer, f"{len(bad_answer)}/{DRAWS} wrong answers, e.g. {bad_answer[:3]}"
    assert not bad_trace, (
        f"{len(bad_trace)}/{DRAWS} traces end on bounds that disagree with the "
        f"answer, e.g. {bad_trace[:3]}"
    )


# --------------------------------------------------------------------------
# 6.10 -- absolute-value equations
# --------------------------------------------------------------------------

def test_6_10_roots_are_correct() -> None:
    for problem in _draw("6.10"):
        match = re.fullmatch(r"\|x(?: ([+-]) (\d+))?\| = (\d+)", _question_math(problem))
        assert match, _question_math(problem)
        shift = 0 if match.group(1) is None else int(match.group(2)) * (1 if match.group(1) == "-" else -1)
        radius = int(match.group(3))
        expected = f"x = {shift + radius} \\text{{ or }} x = {shift - radius}"
        assert problem.answer == expected, (problem.question_template, problem.answer, expected)


# --------------------------------------------------------------------------
# family-wide structural properties
# --------------------------------------------------------------------------

FAMILY = ("5.6", "6.9", "6.10", "6.11")


@pytest.mark.parametrize("stage", FAMILY)
def test_latex_is_well_formed(stage: str) -> None:
    """Balanced, non-nested `$`. 6.11 emitted `$= $-2 < x < 10$$` in 200/200."""
    for problem in _draw(stage, draws=200):
        for step in problem.steps:
            content = step.content
            assert content.count("$") % 2 == 0, (stage, content)
            # Non-nested: no `$` may open while another is already open, which
            # shows up as an odd-indexed `$` immediately followed by `$...`.
            assert "$$" not in content, (stage, f"nested/empty math span: {content!r}")
            for span in re.findall(r"\$([^$]*)\$", content):
                assert "$" not in span, (stage, content)


@pytest.mark.parametrize("stage", FAMILY)
def test_no_trace_line_restates_its_predecessor(stage: str) -> None:
    """A line that repeats the line above it is ceremony -- zero transformation.

    6.10 had three consecutive lines rendering the same pair of roots; 6.9 and
    6.11 each ended on a `$= {answer}$` echo of the line before it.
    """
    for problem in _draw(stage, draws=200):
        contents = [s.content for s in problem.steps]
        for earlier, later in zip(contents, contents[1:]):
            normalise = lambda text: re.sub(r"[\s$]|\\quad|\\text\{ or \}|\\lor", "", text)
            assert normalise(earlier) != normalise(later), (
                f"{stage}: consecutive trace lines are identical after "
                f"normalisation:\n  {earlier!r}\n  {later!r}"
            )


@pytest.mark.parametrize("stage", FAMILY)
def test_trace_uses_one_minus_glyph(stage: str) -> None:
    """Within a trace, subtraction is always U+2212 -- never the ASCII hyphen.

    The question stays ASCII on purpose (input distribution); mixing both glyphs
    inside the derivation is what must not happen.
    """
    for problem in _draw(stage, draws=200):
        for step in problem.steps:
            stripped = re.sub(r"\\[a-zA-Z]+", "", step.content)   # drop \leq, \text, \quad, \frac
            assert "-" not in stripped, (
                f"{stage}: ASCII hyphen in a trace line, which already uses "
                f"{MINUS!r} elsewhere: {step.content!r}"
            )
