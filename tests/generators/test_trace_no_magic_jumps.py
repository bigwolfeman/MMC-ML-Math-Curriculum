"""A trace may not exhibit a value it never computes, or spell minus two ways.

Both defects were found in stage 37.5 on 2026-07-25, from a training sample
The maintainer pulled off the live run:

    eval: Cov[0][1]=Σ(x−x̄)(y−ȳ)/3=-16/3
    rw:   Cov=[[8/3,−16/3],[−16/3,146/9]]

`146/9` is Cov[1][1]. No line derives it -- it debuts inside the answer, so the
only thing a model can do with it is memorise it. And `−16/3` is spelled with an
ASCII hyphen on one line and U+2212 on the next, which is a token the model must
learn to translate for no mathematical reason, on the path to the answer.

The DSL was *supposed* to prevent the first one. `_validate_groundedness` let a
line introduce any literal so long as the payload contained a relational symbol
-- and `=` is on every line, so the gate was vacuous. `strict_grounding=True`
replaces that with a real test: some side of the relation must be built from
already-known values by an arithmetic operator.

These tests are what keep the two fixed. The failure mode they guard is a future
edit that reintroduces a fused line to save tokens.
"""
from __future__ import annotations

import random
import re

import pytest

import olympiad_data.generators  # noqa: F401  registers every generator
from olympiad_data.generators.registry import GeneratorRegistry
from olympiad_data.generators.trace_dsl import Trace, TraceError

# Stages rebuilt around the honest-derivation contract. Every one of these had a
# real defect; each is listed so a regression names the stage rather than a count.
STRICT_STAGES = ("37.5", "37.7", "37.10")

# An ASCII hyphen bound to a digit: a minus sign or a negative number. Hyphens
# inside identifiers (`depends_on`, `l2_reg`) are not minus signs.
ASCII_MINUS = re.compile(r"(?<![A-Za-z_])-\d")


def _generator(stage: str):
    names = GeneratorRegistry.for_stage(stage, instantiate=False)
    return GeneratorRegistry.get(names[0]) if names else None


# --------------------------------------------------------------------------
# The gate itself
# --------------------------------------------------------------------------

def test_strict_grounding_rejects_a_displayed_value():
    """The exact 37.5 line must not be constructible under the gate."""
    trace = (Trace("data=[[0,4],[2,5],[4,−4]], n=3", strict_grounding=True)
             .given("data=[[0,4],[2,5],[4,−4]], n=3")
             .goal("Cov")
             .route("covariance"))
    with pytest.raises(TraceError, match="without computing it"):
        (trace.rw("Cov=[[8/3,−16/3],[−16/3,146/9]]")
              .check("symmetric ✓")
              .answer("x").build())


def test_strict_grounding_accepts_a_computed_value():
    """The same value is fine when a side of the relation derives it."""
    steps = (Trace("data=[[0,4],[2,5],[4,−4]], n=3", strict_grounding=True)
             .given("data=[[0,4],[2,5],[4,−4]], n=3")
             .goal("Cov")
             .route("covariance")
             .eval("Σx=0+2+4=6")
             .eval("Σx²=0²+2²+4²=20")
             .eval("Cov[0][0]=(3·20−6·6)/3²=24/9=8/3")
             .check("8/3≥0 ✓")
             .answer("8/3").build())
    assert len(steps) == 8


def test_strict_grounding_accepts_reduction_to_lowest_terms():
    """`m=62/38=31/19` carries no operator but is a real transformation.

    Rejecting it would push generators to hide the reduction instead, which is
    the defect this whole gate exists to stop.
    """
    steps = (Trace("num=62, den=38", strict_grounding=True)
             .given("num=62, den=38")
             .goal("m")
             .route("regression")
             .eval("m=62/38=31/19")
             .check("31/19·38=62 ✓")
             .answer("31/19").build())
    assert any("31/19" in s.content for s in steps)


def test_literal_extractor_does_not_fuse_list_separators():
    """`[−16/3,146/9]` is two values; reading `3,146` as one hid the real one."""
    from olympiad_data.generators.trace_dsl import _literals
    assert _literals("[[8/3,−16/3],[−16/3,146/9]]") == {"8", "3", "16", "146", "9"}
    # Genuine grouped thousands still parse as one number.
    assert _literals("1,000+2,500=3,500") == {"1000", "2500", "3500"}


def test_integer_vector_entries_count_as_known_once_shown():
    """`Ax=[80,144]` states 80 and 144, whatever the comma is read as.

    `80,144` is one number in `1 + 80,144` and two in `Ax=[80,144]`, and
    nothing local decides which. Detection uses the grouped reading (see
    `_literals`); the split reading only widens what counts as KNOWN, so a
    later line citing an element of a vector the trace already showed is not
    rejected as unstated.
    """
    from olympiad_data.generators.trace_dsl import _grounded_literals
    assert {"80", "144"} <= _grounded_literals("Ax=[80,144]")
    assert {"34", "51", "63", "144"} <= _grounded_literals("AB=[[34,−51],[−63,144]]")
    assert "12345" in _grounded_literals("12,345 items")


def test_grouped_thousands_inside_parens_is_not_split():
    """`v_11(1,101^9−1)` states 1101, not 1 and 101.

    Splitting on bracket depth alone rejected this honest stage-16 trace. A
    false rejection is a hard build failure, while the grouped reading loses no
    rejections: a display-only `rw: Ax=[80,144]` is caught either way, because
    the fused `80144` is exactly as absent from the question as its parts.
    """
    steps = (Trace("compute v_11(1,101^9−1)", strict_grounding=True)
             .given("n=1,101^9−1")
             .goal("v_11(1,101^9−1)")
             .route("lifting_exponent")
             .eval("v_11(1,101−1)=v_11(1,100)=2")
             .check("2≥1 ✓")
             .answer("2").build())
    assert len(steps) == 6


def test_display_only_integer_vector_is_still_rejected():
    """The grouped reading must not weaken the gate it was chosen for."""
    trace = (Trace("A=[[4,8],[7,2]], x=[10,8]", strict_grounding=True)
             .given("A=[[4,8],[7,2]], x=[10,8]")
             .goal("Ax")
             .route("matvec"))
    with pytest.raises(TraceError, match="without computing it"):
        trace.rw("Ax=[80,144]").check("done ✓").answer("[80,144]").build()


# --------------------------------------------------------------------------
# The stages
# --------------------------------------------------------------------------

@pytest.mark.parametrize("stage", STRICT_STAGES)
def test_every_answer_value_is_derived_before_the_answer(stage):
    """No answer component may debut in the `answer:` line."""
    gen = _generator(stage)
    assert gen is not None, f"{stage} has no registered generator"
    atom = re.compile(r"-?\d+(?:/\d+)?")
    for seed in range(60):
        problem = gen.generate(_rng=random.Random(seed))
        lines = [s.content for s in problem.steps]
        derivation = "\n".join(ln for ln in lines if not ln.startswith("answer:"))
        derived = set(atom.findall(derivation.replace("−", "-")))
        for value in atom.findall(str(problem.answer).replace("−", "-")):
            if len(value.lstrip("-")) <= 1 and "/" not in value:
                continue  # single digits collide by chance
            assert value in derived, (
                f"{stage} seed {seed}: answer value {value!r} appears in no "
                f"derivation line:\n" + "\n".join(lines)
            )


@pytest.mark.parametrize("stage", [f"37.{i}" for i in range(1, 13)])
def test_band37_traces_use_one_minus_glyph(stage):
    """U+2212 everywhere in a trace body, never an ASCII hyphen.

    The generator's display formatter and `exact_linear.lit_*` disagreed, so a
    value could be derived as `-16/3` and answered as `−16/3`.
    """
    gen = _generator(stage)
    assert gen is not None, f"{stage} has no registered generator"
    for seed in range(40):
        problem = gen.generate(_rng=random.Random(seed))
        for step in problem.steps:
            assert not ASCII_MINUS.search(step.content), (
                f"{stage} seed {seed}: ASCII minus in trace line: {step.content!r}"
            )


def test_covariance_derives_the_lower_right_entry():
    """37.5's specific bug: Cov[1][1] existed only in the answer."""
    gen = _generator("37.5")
    for seed in range(40):
        problem = gen.generate(_rng=random.Random(seed))
        lines = [s.content for s in problem.steps]
        assert any(ln.startswith("eval: Cov[1][1]=") for ln in lines), (
            "no line computes Cov[1][1]:\n" + "\n".join(lines)
        )


def test_regression_derives_both_slope_and_intercept():
    """37.7's specific bug: `rw: m=…, c=…` showed neither computation.

    The intercept's derivation moved on 2026-07-28. It used to be one fused
    line, `c=(Σy−m·Σx)/n`, which this test pinned by its literal `c=(` prefix.
    That line was the stage's only fraction arithmetic and fused five
    operations; on the live run every wrong holdout sample had a correct slope
    and an intercept that failed inside it. It is now Cramer's rule --
    `cnum=Σy·Σx²−Σx·Σxy` on its own line, then `c=cnum/den` -- so the
    derivation is still fully shown, just one line earlier and in integers.

    So this asserts the PROPERTY (both fitted values are computed on-trace from
    stated quantities) rather than one spelling of it: an `eval:` line must
    build each numerator with an arithmetic operator, and neither value may
    first appear at the answer.
    """
    gen = _generator("37.7")
    seen = 0
    for seed in range(60):
        problem = gen.generate(_rng=random.Random(seed))
        lines = [s.content for s in problem.steps]
        if any("rejected:" in ln for ln in lines):
            continue  # the degenerate lane legitimately stops early
        seen += 1
        assert any(ln.startswith("eval: m=") for ln in lines), (
            "no line states the slope:\n" + "\n".join(lines)
        )
        assert any(ln.startswith("eval: c=") for ln in lines), (
            "no line states the intercept:\n" + "\n".join(lines)
        )
        # Both numerators must be BUILT, not asserted: the operator is what
        # separates a derivation from a magic jump.
        for name in ("num=", "cnum="):
            built = [
                ln for ln in lines
                if ln.startswith(f"eval: {name}") and ("·" in ln or "²" in ln)
            ]
            assert built, (
                f"{name[:-1]} is never computed from stated sums — that is the "
                f"magic jump this test exists to catch:\n" + "\n".join(lines)
            )
    assert seen > 0, "no non-degenerate samples drawn"
