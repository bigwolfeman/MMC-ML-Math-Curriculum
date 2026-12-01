"""Sibling-stage specs for the 71-84 breadth band: the data types and the registry.

Why sibling stages exist
------------------------
Every question in bands 71-84 comes from ``verified_goal._question``: twelve
generic frames ("Validate the ... gate from ...; return the exact result")
filled with a ``surface`` data string. M71 measured that 104 of the 121 stages
never ask for the quantity their answer gives, 16 more only print a closed term,
and one asks (``traces/QUESTIONS-71-84.md``). A question that does not ask for
its answer breaks the pretraining contract: the trace shape and the target are
fixed by a stage convention the model never sees.

Old stages are never edited (maintainer ruling R1). A sibling stage reuses the old
stage's certified builder (the instance and its ``checks``) and its renderers
(the DSL derivation) unchanged, and replaces only the question with one that
states every given and asks for exactly the answer quantity. The answer moves to
the canonical sibling notation (STYLE.md §3.1).

This module is pure data: no generator registry and no certification import, so
both the generator module and the answer binder can import the specs.

A spec supplies one function, ``ask(checks, old_answer) -> Ask``:

* ``question`` -- the grounded question. It may read only the INPUT fields of
  the checks (never a certified output such as ``N`` or ``converges``), and its
  wording must not depend on the answer (D-16: a word that varies with the
  verdict is a free answer). ``tests/generators/test_verified_goal_siblings.py``
  checks both on every registered sibling.
* ``given`` -- the trace ``given:`` payload (canonical symbols), or None for
  ``given: P0`` when the echo would pass the DSL token ceiling.
* ``goal`` -- the trace ``goal:`` payload: names the unknown the question asks
  for, no literals.
* ``answer`` -- the sibling answer. It is computed from ``old_answer`` and the
  checks, so the answer binder can recompute it from the PARENT stage's
  independent binder (``_answer_bind``) instead of trusting the generator.
* ``tail`` -- extra derivation lines appended after the rendered checks, for a
  step the old renderer does not show (never a restatement of the answer).

NEW-instance siblings (the old instance cannot be asked about honestly) also
supply ``build(rng) -> (checks, old_answer)``; their checks use ops registered
in the sibling op modules, with a renderer beside each.
"""
from __future__ import annotations

import random
from dataclasses import dataclass, field
from fractions import Fraction
from typing import Callable, Optional, Sequence

from olympiad_data.generators.trace_notation import MINUS

__all__ = [
    "Ask", "Sibling", "SIBLINGS", "SPEC_MODULES", "load_specs", "sibling", "grp", "rat", "tup",
    "find_check", "LABEL_SEP",
]

# Spec modules, one per band cluster. Each registers into SIBLINGS at import.
# Add a module here (and nowhere else): the generator module and the answer
# binder both load this list, so a spec cannot be generated without a binder.
SPEC_MODULES = (
    "olympiad_data.generators.verified_goal_siblings_71",
    "olympiad_data.generators.verified_goal_siblings_72_73",
    "olympiad_data.generators.verified_goal_siblings_74_76",
    "olympiad_data.generators.verified_goal_siblings_81_84",
    "olympiad_data.generators.verified_goal_siblings_77_80",
)

# The field separator of a multi-field sibling answer (STYLE.md §3.1: a comma
# with no space after it is a thousands separator and nothing else).
LABEL_SEP = ", "

SHAPES = ("VAL", "VERD", "VV")


@dataclass(frozen=True, slots=True)
class Ask:
    question: str
    # None: the trace's ``given:`` line is ``given: P0`` (it names the data
    # record) and the instance is disclosed in the question only. For a stage whose DSL record would pass the 512-token
    # ceiling with the echo (83.9, 79.16); the parents made the same trade
    # (``restate_surface`` in 78.2/80.8/83.1/83.8/84.3, test_token_budget_repair).
    given: Optional[str]
    goal: str
    answer: str
    tail: tuple[str, ...] = ()


AskFn = Callable[[Sequence[dict], Optional[str]], Ask]
BuildFn = Callable[[random.Random], tuple[list[dict], str]]
AcceptFn = Callable[[Sequence[dict]], bool]


@dataclass(frozen=True, slots=True)
class Sibling:
    stage: str
    beside_of: Optional[str]
    shape: str
    ask: AskFn
    # NEW-instance siblings build their own checks; question-only siblings reuse
    # the parent stage's builder (``build is None``).
    build: Optional[BuildFn] = None
    # Redraw filter over the parent's instances (e.g. 71.2's constant sequence,
    # G9 B-8). Applied by rejection sampling, so the admitted distribution is
    # the parent's conditioned on ``accept``.
    accept: Optional[AcceptFn] = None
    # Checks fields the question may read (per op). Everything else in a check
    # is a certified output the question must not print. Used by the tests.
    inputs: dict[str, tuple[str, ...]] = field(default_factory=dict)
    # Tool-record lanes (STYLE.md §8.4): when one stage draws instances whose
    # Lean statements are different theorems (71.17: a geometric series and a
    # p-series), each family is its own lane, so one lane's outcomes stay
    # mutually exclusive. ``lane_of`` reads INPUT fields only (the lane is a
    # function of the question, never of the answer); ``lanes`` lists them all.
    lanes: tuple[str, ...] = ()
    lane_of: Optional[Callable[[Sequence[dict]], str]] = None


SIBLINGS: dict[str, Sibling] = {}


def load_specs() -> dict[str, "Sibling"]:
    """Import every spec module and return the registry."""
    import importlib

    for name in SPEC_MODULES:
        importlib.import_module(name)
    return SIBLINGS


def sibling(stage: str, beside_of: Optional[str], shape: str, *, build: Optional[BuildFn] = None,
            accept: Optional[AcceptFn] = None, inputs: Optional[dict[str, tuple[str, ...]]] = None,
            lanes: tuple[str, ...] = (), lane_of: Optional[Callable[[Sequence[dict]], str]] = None,
            ) -> Callable[[AskFn], AskFn]:
    """Register ``ask`` as the question builder of sibling ``stage``."""
    if shape not in SHAPES:
        raise ValueError(f"shape {shape!r} not in {SHAPES}")
    if bool(lanes) != (lane_of is not None):
        raise ValueError(f"sibling {stage}: `lanes` and `lane_of` go together")

    def deco(fn: AskFn) -> AskFn:
        if stage in SIBLINGS:
            raise ValueError(f"duplicate sibling spec {stage}")
        SIBLINGS[stage] = Sibling(stage=stage, beside_of=beside_of, shape=shape, ask=fn,
                                  build=build, accept=accept, inputs=dict(inputs or {}),
                                  lanes=tuple(lanes), lane_of=lane_of)
        return fn

    return deco


# ---------------------------------------------------------------------------
# Canonical sibling notation (STYLE.md §3.1; reference: scripts/trace_design/notation.py)
# ---------------------------------------------------------------------------


def grp(n: int) -> str:
    """Integer: groups of three joined by ``,`` from 1000 up; U+2212 sign."""
    n = int(n)
    return (MINUS if n < 0 else "") + f"{abs(n):,}"


def rat(value) -> str:
    """Rational ``p/q`` in lowest terms, sign on ``p``; an integer when ``q = 1``."""
    v = Fraction(value)
    if v.denominator == 1:
        return grp(v.numerator)
    return f"{grp(v.numerator)}/{grp(v.denominator)}"


def tup(*values) -> str:
    return "(" + ", ".join(rat(v) for v in values) + ")"


def find_check(checks: Sequence[dict], op: str) -> dict:
    for check in checks:
        if check.get("op") == op:
            return check
    raise KeyError(f"no {op!r} check in record")
