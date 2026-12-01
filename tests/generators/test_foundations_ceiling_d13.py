"""D-13: the two FOUNDATIONS stages that were over the 512-token ceiling.

3.13 (`fraction_multistep`) and 4.10.5 (`decimal_pemdas_3op_full`) were invisible
to every earlier over-budget scan because those scans measured at
``difficulty=0.5`` while ``normalize_generation_difficulty`` pins training to
1.0. At 1.0 they measured 56/400 and 10/400 draws over the ceiling.

``test_token_budget_repair.py`` owns the token-count assertion for both. This
file owns the things a token count cannot see:

* the answer is right, checked by re-evaluating the QUESTION from scratch here
  rather than trusting anything the generator computed;
* the instance-level invariants the repair actually installed, so a future edit
  that re-introduces the expensive or degenerate instance fails on the
  invariant instead of waiting for a rare draw to breach the ceiling;
* the notation contract, which is load-bearing signal at this depth of the
  curriculum.

Every draw here uses ``difficulty=1.0`` explicitly. Measuring these two stages
at the signature default of 0.5 reports them clean and is the exact confound
that hid them.
"""
from __future__ import annotations

import random
import re
from decimal import Decimal
from fractions import Fraction

import pytest

import olympiad_data.generators  # noqa: F401  registers every generator
from olympiad_data.generators.registry import GeneratorRegistry

DRAWS = 400
CEILING = 512

MINUS = "−"  # U+2212 MINUS SIGN -- the only minus a trace line may use


def _draw(stage: str, n: int = DRAWS):
    names = GeneratorRegistry.for_stage(stage, instantiate=False)
    assert names, f"{stage} has no registered generator"
    generator = GeneratorRegistry.get(names[0])
    out = []
    for seed in range(n):
        # These bands still reach the global RNG from helpers, so seed both.
        random.seed(seed)
        out.append(generator.generate(difficulty=1.0, _rng=random.Random(seed)))
    return out


# ---------------------------------------------------------------------------
# Independent re-evaluation of the printed question
# ---------------------------------------------------------------------------

#: Binary operators, as `symbol_spin.SYMBOL_VARIANTS` renders them. Every
#: generator here emits an operator as `f" {spin_x(rng)} "`, so an operator
#: always carries surrounding spaces and a fraction bar never does. That is the
#: ONLY thing separating the two when both spin to a bare slash: `2/29 / 8/38`
#: is `(2/29) ÷ (8/38)`, and a reader disambiguates it exactly the same way.
_OPERATORS = (
    (r" \times ", " * "),
    (r" \cdot ", " * "),
    (" × ", " * "),
    (" · ", " * "),
    (r" \div ", " \x01 "),
    (" ÷ ", " \x01 "),
    (" / ", " \x01 "),
    (r" \+ ", " + "),
    (r" \- ", " - "),
    (" − ", " - "),
)


#: Operand atoms, longest first: LaTeX fraction, bare fraction, decimal,
#: integer. Order matters -- `66.5` must not be read as the integer `66`.
_ATOM = re.compile(
    r"\\frac\{(\d+)\}\{(\d+)\}"   # \frac{n}{d}
    r"|(\d+)/(\d+)"               # n/d  (no spaces: a fraction bar, not ÷)
    r"|(\d+\.\d+)"                # 66.5
    r"|(\d+)"                     # 19
)


def _atom_source(match: re.Match) -> str:
    latex_num, latex_den, num, den, decimal, integer = match.groups()
    if latex_num is not None:
        return f"Fraction({latex_num},{latex_den})"
    if num is not None:
        return f"Fraction({num},{den})"
    if decimal is not None:
        return f"Fraction('{decimal}')"
    return f"Fraction({integer})"


def _expression_of(problem) -> str:
    """The printed question, rewritten as Python source over ``Fraction``.

    Reads ``question_template``: the symbol spinners run inside ``generate()``,
    so the template already carries the notation variant that reaches training;
    only the ``{{...QUERY}}`` slot is filled later by the spinner.
    """
    text = re.sub(r"\{\{[A-Z_]+\}\}", "", problem.question_template).strip()
    assert text.endswith("?"), text
    text = text[:-1].strip().replace("$", "").replace(",", "")

    for src, dst in _OPERATORS:
        text = text.replace(src, dst)
    # One left-to-right pass so every operand is consumed as a whole atom and
    # no substitution can reach inside an already-rewritten one.
    text = _ATOM.sub(_atom_source, text)
    return text.replace("\x01", "/").strip()


def _evaluate(expression: str) -> Fraction:
    """Evaluate the expression exactly, with no generator code in the path."""
    assert "\\" not in expression, f"unparsed LaTeX left in {expression!r}"
    return eval(expression, {"__builtins__": {}}, {"Fraction": Fraction})  # noqa: S307


def _printed_divisor(problem) -> str:
    """The divisor exactly as the question prints it, commas stripped.

    Read off the RAW template on purpose. Taking it from `_expression_of`
    output silently yields `Fraction(19)`, which matches no digit pattern, so
    every draw gets skipped and the assertion below never runs -- a test that
    passes because it tested nothing.
    """
    text = problem.question_template.rstrip("?").rstrip("$").replace(",", "")
    return re.split(r"\\div|÷|/", text)[-1].strip()


def _fraction_of_answer(answer: str) -> Fraction:
    bare = answer.replace(",", "").strip()
    if "/" in bare:
        num, den = bare.split("/")
        return Fraction(int(num), int(den))
    return Fraction(Decimal(bare))


# ---------------------------------------------------------------------------
# Correctness: every answer re-derived from the question
# ---------------------------------------------------------------------------


@pytest.mark.parametrize("stage", ["3.13", "4.10.5"])
def test_every_answer_recomputes_from_the_printed_question(stage):
    """Re-evaluate the expression from the question text and compare.

    Deliberately independent: nothing here calls the generator's evaluator, its
    step builders, or the certification oracles. A generator that is
    self-consistently wrong passes those and fails this.
    """
    for problem in _draw(stage):
        expression = _expression_of(problem)
        expected = _evaluate(expression)
        got = _fraction_of_answer(problem.answer)
        assert got == expected, (
            f"{stage} answer {problem.answer!r} != {expected} for {expression!r}"
        )


# ---------------------------------------------------------------------------
# The invariants the D-13 repair installed
# ---------------------------------------------------------------------------


def test_4_10_5_never_normalises_a_divisor_the_question_shows_as_an_integer():
    """The `shift:` line was the whole 4.10.5 overflow.

    `(a+b*c)/d` built its divisor as ``Decimal("19.0")`` while the question
    rendered ``19``, so `_div_dec_steps` emitted a `shift:` line normalising
    ``3,337.54 ÷ 19.0`` to ``33,375.4 ÷ 190`` -- and every `divide:` line under
    it carried one extra digit in all three of its operands. Rebuilding the
    divisor as an exact integer took worst-of-400 from 536 to 471.

    A `shift:` step is legitimate in the sibling patterns (`a/b+c*d`,
    `a*(b-c/d)`) where the divisor really is a decimal. It is only ever wrong
    when the question shows a bare integer, which is what this asserts.
    """
    checked = 0
    offenders = []
    for problem in _draw("4.10.5"):
        if problem.problem_type != "(a+b*c)/d":
            continue  # the other patterns divide by a genuine decimal
        assert re.fullmatch(r"\d+", _printed_divisor(problem)), problem.question_template
        checked += 1
        if any(step.operation == "shift" for step in problem.steps):
            offenders.append(problem.question_template)
    assert checked > 30, f"only {checked} draws exercised the pattern; test is vacuous"
    assert not offenders, (
        f"{len(offenders)} draws normalise an integer divisor. Each costs a "
        f"`shift:` line plus one digit in every operand of every `divide:` "
        f"line, which is what put 4.10.5 over the {CEILING}-token ceiling. "
        f"Build the divisor as `Decimal(d_int)`, not `Decimal(f'{{d}}.0')`.\n"
        f"  first: {offenders[0]}"
    )


def test_4_10_5_never_divides_by_a_degenerate_divisor():
    """`÷ 1` and `÷ <the intermediate>` are both answer-copy instances.

    The original candidate pool fell back to ``[1]`` when nothing in [2,20]
    divided the intermediate -- 10.9% of the `(a+b*c)/d` pattern. A long
    division whose every line is ``n ÷ 1 = n`` derives nothing and makes the
    answer a verbatim copy of the preceding `result:` line, at 10-15x answer
    weight. Widening the search band instead produces the mirror-image defect
    (a prime intermediate gives ``÷ 579,757`` and the answer ``0.01``), so this
    asserts BOTH ends: the divisor must be >= 2 and must leave a quotient of at
    least two digits.
    """
    checked = 0
    for problem in _draw("4.10.5"):
        if problem.problem_type != "(a+b*c)/d":
            continue
        checked += 1
        divisor = _printed_divisor(problem)
        question = problem.question_template
        assert int(divisor) >= 2, f"degenerate divisor 1: {question}"
        quotient_digits = sum(
            1 for step in problem.steps if step.operation == "divide"
        )
        assert quotient_digits >= 2, (
            f"divisor {divisor} leaves a {quotient_digits}-digit quotient in "
            f"{question!r}; the long division derives almost nothing and the "
            f"answer collapses toward 0.01"
        )
    assert checked > 30, f"only {checked} draws exercised the pattern; test is vacuous"


def test_3_13_carries_the_trace_length_budget_its_substages_have():
    """3.13 must keep the length control the 07-04-2026 repair gave 3.13.1-.4.

    That repair added `max_trace_chars` to the four new substages and left the
    deprecated parent alone, so 3.13 kept exactly the operand space the repair
    had removed and went 56/400 over the ceiling while its substages sat at
    383-426. Losing this key is how the recurrence happens a third time.

    The stage is deprecated and excluded from `get_substage_order()`, so nothing
    trains on it -- but `for_stage("3.13")` still resolves it and every audit
    harness samples it.
    """
    from olympiad_data.generators.config.fraction_stages.advanced import (
        FRACTION_MULTISTEP_CONFIG,
    )

    for tier in FRACTION_MULTISTEP_CONFIG.difficulty_tiers:
        assert tier.params.get("max_trace_chars"), (
            f"3.13 tier at threshold {tier.threshold} has no `max_trace_chars`; "
            f"without it a 3-op chain of pairwise-coprime denominators renders "
            f"a 22-line trace with 6-digit numerators and blows the "
            f"{CEILING}-token ceiling"
        )


# ---------------------------------------------------------------------------
# Notation contract
# ---------------------------------------------------------------------------


@pytest.mark.parametrize("stage", ["3.13", "4.10.5"])
def test_trace_subtraction_uses_the_minus_sign_not_a_hyphen(stage):
    """Inside a trace, subtraction is U+2212. The question stays ASCII.

    The grader folds dash variants now, but the corpus must not teach two
    glyphs for one operator: `SCRATCH_MINUS` is the contract and a bare ASCII
    hyphen between two numerals is a violation of it.
    """
    hyphen_between_numerals = re.compile(r"\d\s-\s?\d")
    for problem in _draw(stage, 200):
        for step in problem.steps:
            assert not hyphen_between_numerals.search(step.content), (
                f"{stage} trace line uses an ASCII hyphen for subtraction; the "
                f"notation contract is U+2212 {MINUS!r}.\n  {step.content!r}"
            )


# NOTE: there is deliberately no "the question stays ASCII" assertion here.
# `symbol_spin.SYMBOL_VARIANTS['minus']` is `['-', r'\-', '−']` and questions
# are supposed to spin across all three -- notation robustness on the INPUT
# distribution is the point. The one-glyph rule binds the trace, above, not the
# question.


def test_the_addend_pool_is_never_empty_for_any_reachable_product():
    """`_pick_addend_and_exact_divisor` has no fallback beyond the `a` pool.

    It relies on `a` being able to move the intermediate into a residue class
    that some divisor in [2,20] hits. That is argued from 3 being in range and
    coprime to 10, but the argument runs through `_decimal_to_int`'s trailing-
    zero normalisation, so it is checked rather than asserted. An empty pool
    would be an IndexError inside shard generation.
    """
    from olympiad_data.generators.decimals.pemdas_and_negative import (
        _ADDEND_CANDIDATES,
        _small_exact_divisors,
    )

    rng = random.Random(11)
    for _ in range(300):
        # Every product `b*c` reachable from two 2-int-digit, 1-dp decimals.
        product = Decimal(rng.randint(101, 999) * rng.randint(101, 999)) / Decimal(100)
        admissible = sum(
            1
            for v in _ADDEND_CANDIDATES
            if _small_exact_divisors(Decimal(v) / Decimal(10) + product)
        )
        assert admissible > 0, f"no admissible addend for product {product}"


# ---------------------------------------------------------------------------
# Pretraining contract: the question fixes the trace shape
# ---------------------------------------------------------------------------


@pytest.mark.parametrize("stage", ["3.13", "4.10.5"])
def test_the_same_question_always_produces_the_same_trace_shape(stage):
    """Same question => same sequence of step operations, and same answer.

    The instance surgery moved which instances are drawn; it must not have
    introduced a case-branch the question does not disclose. At each position
    there is exactly one correct next token, so two draws that print the same
    question and then diverge in shape make the target non-unique.
    """
    shapes: dict[str, tuple] = {}
    answers: dict[str, str] = {}
    for problem in _draw(stage, 1200):
        key = problem.question_template
        shape = tuple(step.operation for step in problem.steps)
        if key in shapes:
            assert shapes[key] == shape, (
                f"{stage}: identical question, different trace shape\n"
                f"  {key}\n  {shapes[key]}\n  {shape}"
            )
            assert answers[key] == problem.answer, (
                f"{stage}: identical question, different answer\n"
                f"  {key}\n  {answers[key]!r} vs {problem.answer!r}"
            )
        shapes[key] = shape
        answers[key] = problem.answer


# ---------------------------------------------------------------------------
# Answer quality -- a cost filter must not collapse the answer space
# ---------------------------------------------------------------------------


@pytest.mark.parametrize(
    "stage,min_distinct,max_modal_share",
    [
        # Measured post-repair over 1,200 draws: 3.13 1,195 distinct / modal
        # 0.25%, 4.10.5 1,185 / 0.42%. Both are unchanged from the unrepaired
        # stage. The bounds are loose enough not to be flaky and tight enough
        # to catch the failure that matters: an instance filter selected on
        # COST is not neutral with respect to ANSWER QUALITY (16.11 raised its
        # answer-copy rate 8.56% -> 12.78% purely as a side effect of a token
        # cap). A repair that shrinks tokens by collapsing the answer space is
        # a regression, not a fix.
        ("3.13", 1000, 0.02),
        ("4.10.5", 1000, 0.02),
    ],
)
def test_the_ceiling_repair_did_not_collapse_the_answer_space(
    stage, min_distinct, max_modal_share
):
    answers = [problem.answer for problem in _draw(stage, 1200)]
    distinct = len(set(answers))
    modal = max(answers.count(a) for a in set(answers)) / len(answers)
    assert distinct >= min_distinct, (
        f"{stage} answer space collapsed to {distinct} distinct values over "
        f"{len(answers)} draws"
    )
    assert modal <= max_modal_share, (
        f"{stage} modal answer takes {modal:.2%} of draws; a guessable modal "
        f"answer is directly reward-hackable by `final_answer_exactness`"
    )
