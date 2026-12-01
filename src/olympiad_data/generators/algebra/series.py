"""Series and summation generators.

LIVE:
- ``arith_series`` (6.15.2) -- ``S_n = n(a_1 + a_n)/2``
- ``geom_series``  (6.15.4) -- ``S_n = a_1(1-r^n)/(1-r)``, with the ``r=1`` branch

QUARANTINED (stage ``-2``, not named by any curriculum stage):
- ``series_sigma_10m`` -- evaluating presented ``\\sum`` notation

D-17 (2026-08-01) deleted ``series_arithmetic_10k`` and ``series_geometric_10l``.
Both emitted the unregistered slot ``{{FIND_SUM}}`` and both were superseded IN
THIS FILE by 6.15.2 / 6.15.4; the infinite geometric case is separately live at
``rounded_closure_52_6_1`` (52.6.1), including divergence detection for
``|r| >= 1``. ``configs/atoms/foundations_and_elementary_algebra.yaml`` records
``alg.seq.arithmetic_series_sum`` / ``alg.seq.geometric_series_sum`` as covered
by exactly those live stages.

``series_sigma_10m`` was kept because **no live generator asks the model to
evaluate sigma notation**. Swept every stage != -2 for a question containing
``\\sum_{``: zero hits. ``stage36_geometric_series_36_11`` uses ``Σ r^k`` only as
internal trace shorthand -- index/bound syntax is never the thing being taught.
That makes this a real corpus gap, not a duplicate.

It is now **slot-clean, not graduation-ready**: it predates the canonical trace
DSL and has no certification oracle.
"""

import random
import math
from typing import Dict, Any, List, Optional, Tuple

from olympiad_data.generators.base import (
    ProblemGenerator,
    Problem,
    ReasoningStep,
    Domain,
)
from olympiad_data.generators.registry import GeneratorRegistry
from olympiad_data.core.symbol_spin import SCRATCH_DIV, SCRATCH_MINUS, SCRATCH_PLUS, SCRATCH_TIMES


def _rser_fmt(n: int) -> str:
    if n < 0:
        return f"{SCRATCH_MINUS}{abs(n):,}"
    return f"{n:,}"


def _rser_step(content: str, operation: str) -> ReasoningStep:
    return ReasoningStep(content=f"${content}$", operation=operation)


def _rser_select(rng: random.Random, requested: Optional[str], problem_types: List[str]) -> str:
    if requested in problem_types:
        return requested
    return rng.choice(problem_types)


def _rser_question(rng: random.Random, n: int, body: str, *, kind: str) -> str:
    return rng.choice((
        f"Find $S_{{{n}}}$ for the {kind} series ${body}$.",
        f"Compute $S_{{{n}}}$ from ${body}$.",
        f"Determine the first {_rser_fmt(n)}-term sum of ${body}$.",
        f"Return $S_{{{n}}}$ for ${body}$.",
    ))


@GeneratorRegistry.register("arith_series", override=True)
class ResidualArithSeriesGenerator(ProblemGenerator):
    @property
    def stage(self) -> str:
        return "6.15.2"

    @property
    def domain(self) -> Domain:
        return Domain.ALGEBRA

    @property
    def problem_types(self) -> List[str]:
        return ["arith_series_positive", "arith_series_negative_d", "arith_series_zero_start", "arith_series_boundary_n", "arith_series_find_last"]

    def generate(self, problem_type: Optional[str] = None, difficulty: float = 0.5, _rng=None, **kwargs) -> Problem:
        rng = _rng if _rng is not None else random.Random()
        problem_type = _rser_select(rng, problem_type, self.problem_types)
        a1 = 0 if problem_type == "arith_series_zero_start" else rng.choice([1, 9, 10, 99])
        d = -rng.choice([1, 9, 10]) if "negative" in problem_type else rng.choice([1, 2, 9, 10])
        n = rng.choice([9, 10, 99]) if "boundary" in problem_type else rng.randint(5, 12)
        an = a1 + (n - 1) * d
        sn = n * (a1 + an) // 2
        terms = f"{_rser_fmt(a1)} {SCRATCH_PLUS} {_rser_fmt(a1 + d)} {SCRATCH_PLUS} ..."
        if problem_type != "arith_series_find_last":
            question = _rser_question(rng, n, f"{terms} {SCRATCH_PLUS} {_rser_fmt(an)}", kind="arithmetic")
        else:
            question = rng.choice((
                f"Find $S_{{{n}}}$ if $a_1={_rser_fmt(a1)}$ and $a_{{{n}}}={_rser_fmt(an)}$.",
                f"Compute the arithmetic sum with $a_1={_rser_fmt(a1)}$, $a_{{{n}}}={_rser_fmt(an)}$, $n={_rser_fmt(n)}$.",
            ))
        steps = (
            _rser_step(f"a_{{{n}}} = {_rser_fmt(a1)} {SCRATCH_PLUS} ({_rser_fmt(n)} {SCRATCH_MINUS} 1){_rser_fmt(d)}", f"last_term_{problem_type}"),
            _rser_step(f"a_{{{n}}} = {_rser_fmt(an)}", f"compute_last_{problem_type}"),
            _rser_step(f"S_{{{n}}} = {_rser_fmt(n)}({_rser_fmt(a1)} {SCRATCH_PLUS} {_rser_fmt(an)})/2", f"formula_{problem_type}"),
            _rser_step(f"S_{{{n}}} = {_rser_fmt(sn)}", f"result_{problem_type}"),
        )
        return Problem(question, steps, _rser_fmt(sn), self.stage, self.domain, problem_type, difficulty, numeric_answer=float(sn))

    def generate_reasoning(self, problem_data):
        return ()


@GeneratorRegistry.register("geom_series", override=True)
class ResidualGeomSeriesGenerator(ProblemGenerator):
    @property
    def stage(self) -> str:
        return "6.15.4"

    @property
    def domain(self) -> Domain:
        return Domain.ALGEBRA

    @property
    def problem_types(self) -> List[str]:
        return ["geom_series_positive", "geom_series_negative_ratio", "geom_series_ratio_one", "geom_series_boundary_n", "geom_series_boundary_ratio"]

    def generate(self, problem_type: Optional[str] = None, difficulty: float = 0.5, _rng=None, **kwargs) -> Problem:
        rng = _rng if _rng is not None else random.Random()
        problem_type = _rser_select(rng, problem_type, self.problem_types)
        a1 = rng.choice([1, 9, 10])
        r = 1 if problem_type == "geom_series_ratio_one" else (-2 if "negative" in problem_type else (10 if "boundary_ratio" in problem_type else rng.choice([2, 3, 4])))
        n = rng.choice([4, 5, 9, 10]) if "boundary_n" in problem_type else rng.randint(4, 7)
        if r == 1:
            sn = a1 * n
            steps = (
                _rser_step(f"r = 1", f"ratio_{problem_type}"),
                # r = 1 degenerates the geometric formula (0/0), so every term
                # equals a1. State that justification instead of restating r = 1
                # a second time (min_steps forbids dropping the step).
                _rser_step(f"a_i = {_rser_fmt(a1)}", f"case_{problem_type}"),
                _rser_step(f"S_{{{n}}} = {_rser_fmt(a1)} {SCRATCH_TIMES} {_rser_fmt(n)}", f"formula_{problem_type}"),
                _rser_step(f"S_{{{n}}} = {_rser_fmt(sn)}", f"result_{problem_type}"),
            )
        else:
            rn = r ** n
            sn = a1 * (1 - rn) // (1 - r)
            steps = (
                _rser_step(f"r = {_rser_fmt(r)}, n = {_rser_fmt(n)}", f"identify_{problem_type}"),
                _rser_step(f"S_{{{n}}} = {_rser_fmt(a1)}(1 {SCRATCH_MINUS} ({_rser_fmt(r)})^{_rser_fmt(n)})/(1 {SCRATCH_MINUS} {_rser_fmt(r)})", f"formula_{problem_type}"),
                _rser_step(f"({_rser_fmt(r)})^{_rser_fmt(n)} = {_rser_fmt(rn)}", f"power_{problem_type}"),
                _rser_step(f"S_{{{n}}} = {_rser_fmt(sn)}", f"result_{problem_type}"),
            )
        terms = " + ".join(_rser_fmt(a1 * (r ** i)) for i in range(min(4, n)))
        question = _rser_question(rng, n, f"{terms} + ...", kind="geometric")
        return Problem(question, steps, _rser_fmt(sn), self.stage, self.domain, problem_type, difficulty, numeric_answer=float(sn))

    def generate_reasoning(self, problem_data):
        return ()


@GeneratorRegistry.register("series_sigma_10m")
class SigmaNotationGenerator(ProblemGenerator):
    """
    Generator for sigma/summation notation problems (Stage 10.13).

    Produces problems like:
    - "Evaluate $\\sum_{i=1}^{5} i$" with answer "15"
    - "Evaluate $\\sum_{i=1}^{4} 2i$" with answer "20"

    Generates by: pick expression and range, compute sum.
    """

    @property
    def stage(self) -> int:
        return -2  # DEPRECATED: old Stage 10 moved out of active curriculum

    @property
    def domain(self) -> Domain:
        return Domain.ALGEBRA

    @property
    def problem_types(self) -> List[str]:
        return [
            "sum_i",
            "sum_2i",
            "sum_i_squared",
        ]

    def generate(
        self,
        problem_type: Optional[str] = None,
        difficulty: float = 0.5,
        **kwargs,
    ) -> Problem:
        """Generate a sigma notation problem."""
        params = self.get_difficulty_params(difficulty)

        # D-18: `_rng` MUST be resolved BEFORE the lane is drawn. Drawing the
        # lane from the global `random` module made `generate(_rng=Random(s))`
        # non-reproducible -- the same seed picked a different problem_type on
        # every run, so every audit and the shard writer were sampling a
        # distribution they could not replay.
        rng = kwargs.get("_rng", random)

        if problem_type is None:
            problem_type = rng.choice(self.problem_types)

        n = rng.randint(params["n_min"], params["n_max"])

        if problem_type == "sum_i":
            result = n * (n + 1) // 2
            expr = "i"
        elif problem_type == "sum_2i":
            result = 2 * (n * (n + 1) // 2)
            expr = "2i"
        else:  # sum_i_squared
            result = n * (n + 1) * (2 * n + 1) // 6
            expr = "i^2"

        problem_data = {
            "n": n,
            "expr": expr,
            "result": result,
            "problem_type": problem_type,
        }
        steps = self.generate_reasoning(problem_data)

        if expr == "i":
            sigma = rf"\sum_{{i=1}}^{{{n}}} i"
        elif expr == "2i":
            sigma = rf"\sum_{{i=1}}^{{{n}}} 2i"
        else:
            sigma = rf"\sum_{{i=1}}^{{{n}}} i^2"

        question = f"{{{{COMPUTE_QUERY}}}} ${sigma}$"

        return Problem(
            question_template=question,
            steps=steps,
            answer=str(result),
            stage=self.stage,
            domain=self.domain,
            problem_type=problem_type,
            difficulty=difficulty,
            spin_slots={"COMPUTE_QUERY": "COMPUTE_QUERY"},
            numeric_answer=float(result),
        )

    def get_difficulty_params(self, difficulty: float) -> Dict[str, Any]:
        return {
            "n_min": 4,
            "n_max": 6 + int(difficulty * 4),
        }

    def generate_reasoning(
        self,
        problem_data: Dict[str, Any],
    ) -> Tuple[ReasoningStep, ...]:
        n = problem_data["n"]
        expr = problem_data["expr"]
        result = problem_data["result"]

        steps = []

        if expr == "i":
            sigma = rf"\sum_{{i=1}}^{{{n}}} i"
            steps.append(ReasoningStep(
                content=rf"${sigma}$",
                operation="setup",
            ))
            terms = list(range(1, n + 1))
            steps.append(ReasoningStep(
                content=rf"$1 + 2 + 3 + \dots + {n}$",
                operation="expand",
            ))
            steps.append(ReasoningStep(
                content=rf"$\frac{{{n}({n}+1)}}2$",
                operation="formula",
                justification=r"\sum i = n(n+1)/2",
            ))
            steps.append(ReasoningStep(
                content=rf"$= \frac{{{n * (n + 1)}}}{2} = {result}$",
                operation="result",
            ))

        elif expr == "2i":
            sigma = rf"\sum_{{i=1}}^{{{n}}} 2i"
            steps.append(ReasoningStep(
                content=rf"${sigma}$",
                operation="setup",
            ))
            steps.append(ReasoningStep(
                content=rf"$2 \cdot \sum_{{i=1}}^{{n}} i$",
                operation="factor",
            ))
            steps.append(ReasoningStep(
                content=rf"$2 \cdot \frac{{{n}({n}+1)}}{{2}}$",
                operation="formula",
            ))
            steps.append(ReasoningStep(
                content=rf"$= {n}({n}+1) = {result}$",
                operation="result",
            ))

        else:  # i^2
            sigma = rf"\sum_{{i=1}}^{{n}} i^2"
            steps.append(ReasoningStep(
                content=rf"${sigma}$",
                operation="setup",
            ))
            steps.append(ReasoningStep(
                content=rf"$1^2 + 2^2 + 3^2 + \dots + {n}^2$",
                operation="expand",
            ))
            steps.append(ReasoningStep(
                content=rf"$\frac{{{n}({n}+1)(2{n}+1)}}{{6}}$",
                operation="formula",
                justification=r"\sum i^2 = n(n+1)(2n+1)/6",
            ))
            steps.append(ReasoningStep(
                content=rf"$= \frac{{{n} \times {n+1} \times {2*n+1}}}{{6}} = {result}$",
                operation="result",
            ))

        return tuple(steps)
