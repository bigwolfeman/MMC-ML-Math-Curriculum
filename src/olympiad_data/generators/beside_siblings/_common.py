"""Shared machinery of the beside-sibling generators.

A beside sibling is a NEW substage built next to an old one whose lane is
defective (a wrong answer, a non-unique target, a constant verdict, an
instance space too small to learn by anything but memory). The old stage is
never edited (maintainer ruling R1); the requirement each sibling meets is the §8
"Beside-stage requirements" row of its trace-family file under
``docs/specs/02-track-b-curriculum-and-rl/traces/``.

Every sibling generator here:

- names its parent in ``beside_of`` (class attribute and ``cert_payload``);
- writes its DSL answer in the canonical sibling notation of STYLE.md §3.1
  (``fmt_int``/``fmt_q``/``fmt_vec`` below);
- puts on ``cert_payload`` the drawn data (``instance``, a canonical JSON-able
  tuple), the data-computed trace ``branch``, and the fields its oracle in
  ``certification/oracles/beside_siblings.py`` recomputes the answer from. The
  family key is ``sibling_family``, never ``family``: several domain oracles
  (linear_algebra, calculus, ...) dispatch on a payload's ``family`` key for
  every stage of their band and REFUTE a family they do not know.
"""

from __future__ import annotations

import random
from collections.abc import Callable
from dataclasses import dataclass
from fractions import Fraction
from typing import Any, Optional

from olympiad_data.core.types import Domain
from olympiad_data.generators.base import Problem, ProblemGenerator, ReasoningStep
from olympiad_data.generators.cert_payload import encode_cert_payload

from olympiad_data.core.text_norm import RENDER_MINUS as MINUS  # noqa: E402


def fmt_int(n: int) -> str:
    """STYLE §3.1 integer: thousands groups joined by `,`, U+2212 sign."""
    return (MINUS if n < 0 else "") + f"{abs(n):,}"


def fmt_q(x: Fraction | int) -> str:
    """STYLE §3.1 rational: `p/q` in lowest terms, sign on p; integers bare."""
    x = Fraction(x)
    if x.denominator == 1:
        return fmt_int(x.numerator)
    return f"{fmt_int(x.numerator)}/{fmt_int(x.denominator)}"


def fmt_vec(values) -> str:
    """STYLE §3.1 vector: `[a, b]` with the `, ` element separator."""
    return "[" + ", ".join(fmt_q(v) for v in values) + "]"


def fmt_pt(values) -> str:
    """A point or tuple `(a, b)` with the `, ` element separator."""
    return "(" + ", ".join(fmt_q(v) for v in values) + ")"


def par(x: Fraction | int) -> str:
    """A scalar operand, parenthesised when negative so its sign cannot fuse."""
    text = fmt_q(x)
    return f"({text})" if text.startswith(MINUS) else text


def grp(x: Fraction | int) -> str:
    """A coefficient, parenthesised unless it is a non-negative integer, so
    `5/14·c1` cannot read as 5/(14·c1) and `−3·c1` cannot fuse its sign."""
    text = fmt_q(x)
    return text if text.isdigit() or ("," in text and text.replace(",", "").isdigit()) else f"({text})"


@dataclass(frozen=True)
class Draw:
    """What one lane builder returns; the generator turns it into a Problem."""

    question: str
    steps: tuple[ReasoningStep, ...]
    answer: str
    instance: Any
    branch: str
    data: dict


LaneBuilder = Callable[[random.Random], Draw]


class SiblingGenerator(ProblemGenerator):
    """Base class: one substage, a fixed lane table, uniform lane choice.

    Subclasses set ``STAGE``, ``BESIDE_OF``, ``DOMAIN``, ``FAMILY`` and
    ``LANES`` (an ordered mapping lane name -> builder method name).
    """

    STAGE: str = ""
    BESIDE_OF: Optional[str] = None
    DOMAIN: Domain = Domain.ALGEBRA
    FAMILY: str = ""
    LANES: tuple[tuple[str, str], ...] = ()

    beside_of: Optional[str] = None

    def __init_subclass__(cls, **kwargs):
        super().__init_subclass__(**kwargs)
        cls.beside_of = cls.BESIDE_OF

    @property
    def stage(self) -> str:
        return self.STAGE

    @property
    def domain(self) -> Domain:
        return self.DOMAIN

    @property
    def problem_types(self) -> list[str]:
        return [lane for lane, _ in self.LANES]

    def generate_reasoning(self, problem_data):
        return ()

    def generate(self, problem_type: Optional[str] = None, difficulty: float = 1.0,
                 *, max_digits=None, min_digits=None, **kwargs) -> Problem:
        rng = kwargs.get("_rng")
        if rng is None:
            seed = kwargs.get("seed")
            rng = random.Random(seed) if seed is not None else random.Random()
        table = dict(self.LANES)
        if problem_type is None:
            lane = rng.choice([name for name, _ in self.LANES])
        elif problem_type in table:
            lane = problem_type
        else:
            raise ValueError(f"unsupported problem_type {problem_type!r}; expected one of {list(table)!r}")
        draw: Draw = getattr(self, table[lane])(rng)
        payload = {
            "sibling_family": self.FAMILY,
            "stage": self.STAGE,
            "lane": lane,
            "beside_of": self.BESIDE_OF,
            "instance": draw.instance,
            "branch": draw.branch,
            "answer": draw.answer,
            **draw.data,
        }
        return Problem(
            question_template=draw.question,
            steps=draw.steps,
            answer=draw.answer,
            stage=self.STAGE,
            domain=self.DOMAIN,
            problem_type=lane,
            difficulty=1.0,
            symbolic_answer=draw.answer,
            cert_payload=encode_cert_payload(payload),
        )
