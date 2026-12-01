"""37.7's intercept must be an integer numerator over the slope's denominator.

WHAT THIS PINS, AND WHY
-----------------------
At step 6,052,800 of the d512 run, 37.7 was stalling. Every wrong holdout
sample had a CORRECT slope and a WRONG intercept, and the free-run generation
probe put the failure at the first digit of the numerator inside::

    eval: c=(−9−39/86·(−1))/3=(−735/86)/3=−245/86
                              ^ predicted 6, expected 3, p=0.83 on the wrong one

That single `=` fused five operations -- fraction x integer, integer to common
denominator, subtract, divide by n, reduce -- and was the only fraction
arithmetic anywhere in the trace. Solving the normal equations by Cramer's rule
instead gives the intercept the same shape as the slope::

    m = (n·Σxy − Σx·Σy)/D      c = (Σy·Σx² − Σx·Σxy)/D      D = n·Σx² − (Σx)²

so `a·b−c·d` becomes one pattern used three times and every intermediate is an
integer.

The old `check:` line was worse than decorative. It ended `=Σy ✓` with Σy
copyable from line 3, so the model emitted things like
`−39/86−765/86=−9=Σy ✓` -- an arithmetically FALSE equality stamped ✓ -- in
ALL FIVE observed failures. `test_every_arithmetic_line_is_true` is the gate
that a trace line may not assert a false equality; `test_check_line_is_integer_only`
keeps the check on ground where fraction pattern-completion cannot satisfy it.
"""
from __future__ import annotations

import ast
import operator
import random
import re
from fractions import Fraction

import pytest

import olympiad_data.generators  # noqa: F401  registers every generator
from olympiad_data.generators.registry import GeneratorRegistry

STAGE = "37.7"
DRAWS = 600

_ASCII = str.maketrans({"−": "-", "·": "*"})

_BINOP = {
    ast.Add: operator.add,
    ast.Sub: operator.sub,
    ast.Mult: operator.mul,
    ast.Div: operator.truediv,
}


def _exact(expr: str) -> Fraction:
    """Evaluate an arithmetic expression in EXACT rational arithmetic.

    Not `eval`: float division makes two spellings of the same value differ in
    the last bit, so `(6−−9/28·(−2))/3` and `(75/14)/3` compare unequal and the
    test reports a false positive on a line that is arithmetically correct.
    Also keeps the evaluator to four numeric operators over integer literals.
    """
    def walk(node):
        if isinstance(node, ast.Expression):
            return walk(node.body)
        if isinstance(node, ast.Constant) and isinstance(node.value, int):
            return Fraction(node.value)
        if isinstance(node, ast.UnaryOp) and isinstance(node.op, (ast.USub, ast.UAdd)):
            value = walk(node.operand)
            return -value if isinstance(node.op, ast.USub) else value
        if isinstance(node, ast.BinOp) and type(node.op) in _BINOP:
            return _BINOP[type(node.op)](walk(node.left), walk(node.right))
        raise ValueError(f"unsupported node {ast.dump(node)}")

    return walk(ast.parse(expr, mode="eval"))


def _problems():
    names = GeneratorRegistry.for_stage(STAGE, instantiate=False)
    assert names, f"{STAGE} has no registered generator"
    generator = GeneratorRegistry.get(names[0])
    out = []
    for seed in range(DRAWS):
        problem = generator.generate(_rng=random.Random(seed))
        if problem.answer.startswith("rejected"):
            continue  # the degenerate-denominator lane has no fitted values
        out.append(problem)
    assert out, "every draw hit the rejected lane; assertions below would be vacuous"
    return out


@pytest.fixture(scope="module")
def problems():
    return _problems()


def _line(problem, prefix: str, op: str = "eval") -> str:
    """The single `op:` line whose payload starts with `prefix`.

    `op` matters: `den=` also opens the `gate: den=56≠0 → ÷56` line, so a
    payload-only match returns two hits and the caller parses the wrong one.
    """
    hits = [
        s.content.split(":", 1)[1].strip()
        for s in problem.steps
        if s.content.split(":", 1)[0].strip() == op
        and s.content.split(":", 1)[1].strip().startswith(prefix)
    ]
    assert len(hits) == 1, f"expected exactly one {op}:{prefix!r} line, got {hits}"
    return hits[0]


def test_every_arithmetic_line_is_true(problems):
    """No trace line may assert an equality that is arithmetically false.

    This is the property the model violated five times out of five while
    stamping the line ✓. A generator that emits a false chain teaches that the
    ✓ follows from the shape of the line rather than from the arithmetic.
    """
    checked = 0
    for problem in problems:
        for step in problem.steps:
            op, _, payload = step.content.partition(":")
            if op.strip() not in ("eval", "check"):
                continue
            body = payload.replace("✓", "").strip().translate(_ASCII)
            # Lines carrying two comma-separated relations (`Σx=…, Σy=…`) are
            # split so each chain is evaluated on its own.
            for chain in body.split(","):
                sides = [s.strip() for s in chain.split("=") if s.strip()]
                numeric = []
                for side in sides:
                    if not re.fullmatch(r"[-+*/()0-9\s]+", side):
                        continue  # a name like `cnum` or a Σ-expression head
                    numeric.append(_exact(side))
                if len(numeric) < 2:
                    continue
                assert len(set(numeric)) == 1, (
                    f"{STAGE} emits a FALSE equality: {step.content!r} -- the "
                    f"chain {chain!r} evaluates to {sorted(set(numeric))}"
                )
                checked += 1
    assert checked > 3 * len(problems), (
        f"only {checked} equality chains evaluated over {len(problems)} problems; "
        f"the parser is skipping lines and this test is near-vacuous"
    )


def test_intercept_line_is_a_bare_ratio_not_a_fused_fraction(problems):
    """`c=` may divide and reduce. It may NOT multiply, and may not use m.

    The failure mode was `c=(Σy−m·Σx)/n`, which needs the slope as a FRACTION
    and multiplies it by an integer. Forbidding `*` on this line forbids that
    shape without constraining anything legitimate: cnum and den are already
    derived, so the only work left is one division and an optional reduction.
    """
    for problem in problems:
        c_line = _line(problem, "c=")
        assert "·" not in c_line, (
            f"{STAGE} intercept line multiplies: {c_line!r}. The intercept must "
            f"be cnum/den, with cnum derived on its own line as a difference of "
            f"two products."
        )
        assert re.fullmatch(r"c=[−-]?\d+/\d+(=[−-]?\d+(/\d+)?)?", c_line), (
            f"{STAGE} intercept line is not a bare (optionally reduced) ratio: "
            f"{c_line!r}"
        )


def test_intercept_equals_cnum_over_den_and_matches_the_answer(problems):
    """The derived value is the one that gets answered, via the Cramer form."""
    for problem in problems:
        cnum = Fraction(_line(problem, "cnum=").split("=")[-1].translate(_ASCII))
        den = Fraction(_line(problem, "den=").split("=")[-1].translate(_ASCII))
        answered = Fraction(
            problem.answer.split("intercept=")[1].strip().translate(_ASCII)
        )
        assert cnum / den == answered, (
            f"{STAGE}: derived cnum/den = {cnum}/{den} = {cnum / den} but the "
            f"answer says {answered}"
        )


def test_check_line_is_integer_only(problems):
    """The check must live where fraction pattern-completion cannot satisfy it.

    Cleared of denominators the normal equation is `num·Σx + n·cnum = Σy·den`,
    all integers. The old fractional form let the model write a plausible
    left-hand side and then copy `=Σy ✓` off line 3.
    """
    for problem in problems:
        chk = [s.content for s in problem.steps if s.content.startswith("check:")]
        assert len(chk) == 1, f"expected one check line, got {chk}"
        body = chk[0].split(":", 1)[1].replace("✓", "").strip()
        assert "/" not in body, (
            f"{STAGE} check line contains a fraction: {body!r}. Clear the "
            f"denominators -- num·Σx + n·cnum = Σy·den is integer-only."
        )


def test_token_budget_headroom(problems):
    """Adding the cnum line must not push the answer block past truncation.

    `SyntheticMathDataset` truncates from the RIGHT at 512 and `<|A|>` is last,
    so an overrun destroys the answer rather than the derivation. Measured
    worst case after this change: 461 tokens through the real spin+format path
    (`tests/generators/test_token_budget_repair.py` owns that measurement).
    This cheap proxy guards the trace line count that drives it.
    """
    for problem in problems:
        assert len(problem.steps) <= 13, (
            f"{STAGE} emitted {len(problem.steps)} trace lines; the budget was "
            f"measured at 13 (worst case 461/512 tokens). Re-run the tokenized "
            f"measurement before raising this."
        )
