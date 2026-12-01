"""The question must not hand over the answer (D-15, repaired 2026-07-31).

`verified_goal._question` interpolates the payload's ``surface`` straight into
the visible question, and across bands 71-84 a large number of builders had set
``surface`` to the value they were about to certify. 80.8 asked *"validate the
construction data E[X]=-3/4"* and answered ``E=-3/4``; 78.9's surface was the
answer string character for character. Measured before the repair: 24 of 121
stages leaked on >=50% of draws, 9 on 100%.

Nothing existing caught it. Certification proves the answer is RIGHT.
`test_question_determines_answer` proves the answer is a FUNCTION of the
question -- and a question containing its own answer passes that test
perfectly. The two gates are complements: one fails when the question says too
little, this one fails when it says too much.

Why it matters twice over (CLAUDE.md): answer tokens carry 10-15x weight, so a
copyable answer makes copying the cheapest way to cut loss and the derivation
never becomes causally necessary; and `final_answer_exactness` is a live RL
reward route, so the same copy is directly reward-hackable.

DO NOT pass `problem_type` here -- explicit-problem_type calls route to frozen
smoke-test instances. `problem_type=None` is how training draws.
"""
from __future__ import annotations

import base64
import json
import random
import re

import pytest

from olympiad_data.generators.registry import GeneratorRegistry

DRAWS = 120

#: Above this fraction of draws, "the question contains the answer" stops being
#: an arithmetic coincidence and is the defect.
MAX_LEAK_RATE = 0.5

#: Stages where the answer is legitimately an element of a set the question has
#: to enumerate, so a verbatim match is unavoidable and is not a leak. Each
#: entry needs a reason and stays as tight as the measurement allows.
INHERENT = {
    # argmax over a candidate list. The answer is by definition one of the
    # listed thetas -- withholding the list would make the argmax undefined
    # rather than harder. Same shape as the 26.1 ruling in CLAUDE.md
    # ("the answer is min(S) over a set the question enumerates"). The work is
    # evaluating the likelihood at each candidate.
    "78.3": 1.0,
}


def _band_stages() -> list[str]:
    import olympiad_data.generators  # noqa: F401  registers every generator

    return sorted(
        (
            stage
            for stage in map(str, GeneratorRegistry._by_stage)
            if "." in stage
            and stage.replace(".", "").isdigit()
            and 71 <= int(stage.split(".")[0]) <= 84
        ),
        key=lambda s: (int(s.split(".")[0]), int(s.split(".")[1])),
    )


def _surface(problem) -> str:
    payload = str(problem.cert_payload or "")
    if not payload.startswith("b64:"):
        return ""
    data = json.loads(base64.urlsafe_b64decode(payload[4:]).decode("utf-8"))
    return str(data.get("surface", ""))


def _squash(text: str) -> str:
    return re.sub(r"\s+", "", text)


def states_the_answer(answer: str, surface: str) -> bool:
    """Does `surface` contain the answer, formatting aside?

    Whitespace is stripped because the first version of this check compared raw
    strings and therefore missed 72.6, whose surface read ``min=3, max=21``
    against an answer of ``min=3,max=21`` -- one space apart.

    A compound answer counts as leaked only when EVERY comma/semicolon-separated
    component appears; requiring all of them is what stops a lone shared numeral
    in a long surface from reading as a leak.
    """
    surface = _squash(surface)
    answer = _squash(answer)
    if len(answer) >= 2 and answer in surface:
        return True
    if "=" in answer:  # a `name=` label defeats a naive verbatim test
        value = answer.split("=", 1)[1]
        if len(value) >= 2 and value in surface:
            return True
    parts = [part for part in re.split(r"[,;]", answer) if part]
    if len(parts) >= 2 and all(len(p) >= 2 and p in surface for p in parts):
        return True
    return False


def _leak_rate(stage: str) -> tuple[float, tuple[str, str] | None]:
    names = GeneratorRegistry.for_stage(stage, instantiate=False)
    generator = GeneratorRegistry.get(names[0])
    hits = 0
    example = None
    for seed in range(DRAWS):
        problem = generator.generate(_rng=random.Random(seed))
        surface = _surface(problem)
        answer = str(problem.answer)
        if states_the_answer(answer, surface):
            hits += 1
            if example is None:
                example = (surface, answer)
    return hits / DRAWS, example


@pytest.mark.parametrize("stage", _band_stages())
def test_the_question_does_not_state_the_answer(stage):
    rate, example = _leak_rate(stage)
    ceiling = INHERENT.get(stage, MAX_LEAK_RATE)
    assert rate <= ceiling, (
        f"{stage}: the question states its own answer on {rate:.0%} of "
        f"{DRAWS} draws (ceiling {ceiling:.0%}).\n"
        f"  surface: {example[0]!r}\n"
        f"  answer : {example[1]!r}\n"
        f"`surface` is interpolated into the visible question by "
        f"verified_goal._question, so whatever goes in it is handed to the "
        f"model. State the INSTANCE, not the certified value."
    )


def test_the_inherent_exemptions_still_need_to_be_exempt():
    """An allowlist that outlives its reason is a place to hide a leak."""
    for stage, ceiling in INHERENT.items():
        rate, _ = _leak_rate(stage)
        assert rate > MAX_LEAK_RATE, (
            f"{stage} is exempted at {ceiling:.0%} but now measures {rate:.0%}, "
            f"under the {MAX_LEAK_RATE:.0%} threshold. Drop it from INHERENT so "
            f"the ordinary gate covers it."
        )


def test_78_3_argmax_is_over_a_real_spread():
    """The 78.3 exemption is only safe while the candidate set actually varies.

    Exempting a stage from the leak gate removes the pressure that keeps its
    answer from collapsing, so pin the thing the exemption is trading against:
    if the candidate list froze, the answer would be both stated AND constant.
    """
    generator = GeneratorRegistry.get(
        GeneratorRegistry.for_stage("78.3", instantiate=False)[0]
    )
    answers = {
        str(generator.generate(_rng=random.Random(seed)).answer)
        for seed in range(DRAWS)
    }
    assert len(answers) >= 5, f"78.3 collapsed to {len(answers)} answers: {answers}"


# stage -> (must NOT appear in the surface, must appear, answer prefix or None)
#
# The rate gate above catches a leak that fires often. This catches the exact
# strings that leaked, at any rate, so a partial reintroduction cannot hide
# under the threshold.
REPAIRED = {
    "71.1": (("bounded",), ("terms in",), None),
    "71.2": (("L=",), ("a_n=",), None),
    "71.8": (("bound=",), ("reciprocal",), None),
    "71.9": (("ratio_den", "variant"), ("Σ",), None),
    "71.10": (("S=", "tail"), ("sum 1/(n(n+1))",), None),
    "72.3": (("inf=", "sup="), ("S=",), None),
    "72.5": (("gate=",), ("t=",), None),
    "72.6": (("min=", "max="), ("on [",), None),
    "73.1": (("|w|^2",), (), None),
    "73.3": (("|Disc|",), ("pair=",), None),
    "73.4": (("->",), ("z=",), None),
    "73.5": (("on_circle=", "on_line="), ("z=",), None),
    "73.6": (("coeff",), ("root=",), None),
    "74.9": (("n0=",), (), None),
    # 76.1's answer itself moved: `y0=C` was the question's own `C=` restated,
    # and the op contract makes C the only rational value y takes in this
    # family, so the leak was unfixable while y0 was the answer.
    "76.1": ((), ("C=", "x0="), "dy="),
    # 77.2 (2026-11-06, Q-DSL W3): the question states the inputs |Δx| and f′(x), not the
    # product |dA| the trace derives (two input pairs with one product made one question).
    "77.2": (("undefined", "|dA|="), ("|Δx|≤",), None),
    "77.3": (("->", "both ends"), ("halvings",), None),
    "77.4": (("f'(0)",), ("x0=",), None),
    "77.5": (("I=",), ("f(x)=",), None),
    "77.6": ((": -", ": 0", ": 1"), ("f(x)=",), None),
    "77.7": (("]:",), ("f(x)=",), None),
    "77.8": (("x1=",), ("Newton x0=", "tol"), None),
    "78.1": (("supp(",), (), None),
    "78.3": (("argmax",), ("theta=[",), None),
    "78.4": (("bias=", "var=", "E[T]="), ("theta=", "P=["), None),
    "78.5": (("argmin",), ("models",), None),
    "78.9": ((), ("p=(", "theta=["), None),
    "79.1": (("valid",), (), None),
    "79.2": (("scales by",), ("Q~x^",), None),
    "79.3": (("addition", "mixed"), (), None),
    "79.4": (("net=",), ("dS/dt",), None),
    "79.6": (("total",), ("exponents",), None),
    "79.7": (("I*r^2",), ("(r,I)=", "predict r="), None),
    "79.8": (("net=", "scale ", "sensitivity", "dimensionless"), ("dS/dt=",), None),
    "80.1": (("mu(AuB)", "disjoint"), ("mu:", "A={"), None),
    "80.2": (("sum f*mu",), ("mu:", "f:"), None),
    "80.3": (("int X dmu", "E[X]="), ("mu:", "f:"), None),
    "80.4": (("P>t", "P>=t"), ("support (x,P)", "t="), None),
    "80.5": (("no c exists", "not a density", "nonneg="), ("g(x)=", "window"), None),
    "80.7": (("E[X]=",), ("parts (P,E[X|B])",), None),
    "80.8": (("E[X]=",), ("mu:", "f:"), None),
    "82.3": (("broken", "witness"), ("top ", "bottom "), None),
    "83.6": (("radius2",), ("rotated by i",), None),
    "84.6": (("Bezout",), ("mod",), None),
}


@pytest.mark.parametrize("stage", sorted(REPAIRED))
def test_a_repaired_surface_does_not_regress(stage):
    forbidden, required, answer_prefix = REPAIRED[stage]
    generator = GeneratorRegistry.get(
        GeneratorRegistry.for_stage(stage, instantiate=False)[0]
    )
    seen_required = {needle: False for needle in required}
    for seed in range(DRAWS):
        problem = generator.generate(_rng=random.Random(seed))
        surface = _surface(problem)
        for needle in forbidden:
            assert needle not in surface, (
                f"{stage}: {needle!r} is back in the question surface, which is "
                f"where this stage used to state its own answer (D-15).\n"
                f"  surface: {surface!r}\n  answer : {problem.answer!r}"
            )
        for needle in required:
            seen_required[needle] = seen_required[needle] or needle in surface
        if answer_prefix is not None:
            assert str(problem.answer).startswith(answer_prefix), (
                f"{stage}: answer {problem.answer!r} no longer starts with "
                f"{answer_prefix!r}; see the D-15 note on this stage."
            )
    for needle, seen in seen_required.items():
        assert seen, (
            f"{stage}: the question never states {needle!r} in {DRAWS} draws. "
            f"The instance has to be disclosed -- removing the leak by removing "
            f"the givens trades D-15 for D-11 (unlearnable, not just copyable)."
        )


def test_the_detector_fires_on_a_known_leak():
    """A leak detector that cannot fail is worse than no detector.

    These are the real before/after pairs from the repair, so this fails if the
    matcher is ever loosened past the cases it was built for.
    """
    # verbatim
    assert states_the_answer("H=1;theta=3/4", "H=1;theta=3/4")
    # `name=` label stripped
    assert states_the_answer("w=3-2i", "w=(0+2i)z+(3-3i), z=1/2+0i -> 3-2i")
    # whitespace only (the 72.6 miss)
    assert states_the_answer("min=3,max=21", "f=['3','0','2'] on [-1,3], min=3, max=21")
    # compound, components separated in the surface (79.8)
    assert states_the_answer(
        "net=-2;scale=9", "balance net=-2; group dimensionless; scale=9"
    )

    # ...and does NOT fire on a surface that only shares one numeral.
    assert not states_the_answer("min=-2,max=-1", "f=2,-4,1 on [2,3]")
    assert not states_the_answer("E=-3/4", "mu: a=1, b=1; f: a=-2, b=-1; A={a}, B={b}")
    assert not states_the_answer("inv=17", "a=3 mod 25")
