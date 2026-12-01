"""Sequence generators.

LIVE:
- ``arith_seq``  (6.15.1) -- arithmetic nth term, ``a_n = a_1 + (n-1)d``
- ``geom_seq``   (6.15.3) -- geometric nth term, ``a_n = a_1 r^(n-1)``

QUARANTINED (stage ``-2``, not named by any curriculum stage):
- ``sequence_fibonacci_10j`` -- two-seed linear recursion

D-17 (2026-08-01) deleted ``sequence_arithmetic_10h`` and
``sequence_geometric_10i``. Both emitted the unregistered slot ``{{FIND_TERM}}``
and both were superseded IN THIS FILE: 6.15.1 and 6.15.3 compute the same nth
term from the same formula, and additionally solve for ``d``/``r``/``n`` given
the others. ``configs/atoms/foundations_and_elementary_algebra.yaml`` records
``alg.seq.arithmetic_nth_term`` / ``alg.seq.geometric_nth_term`` as covered by
exactly those two live stages. Repairing question templates on a strictly weaker
duplicate that nothing trains on is not worth the maintenance.

``sequence_fibonacci_10j`` was kept because no live generator teaches a sequence
defined by two seeds plus a recurrence. The closest live content,
``rounded_closure_55_5``, does run ``ways(k)=ways(k-1)+ways(k-2)`` -- but as a
stair-counting DP at band 55, with no earlier on-ramp and never named as a
sequence skill.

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


def _rseq_fmt(n: int) -> str:
    if n < 0:
        return f"{SCRATCH_MINUS}{abs(n):,}"
    return f"{n:,}"


def _rseq_step(content: str, operation: str) -> ReasoningStep:
    return ReasoningStep(content=f"${content}$", operation=operation)


def _rseq_select(rng: random.Random, requested: Optional[str], problem_types: List[str]) -> str:
    if requested in problem_types:
        return requested
    return rng.choice(problem_types)


def _rseq_question(rng: random.Random, symbol: str, n: int, body: str) -> str:
    return rng.choice((
        f"Find ${symbol}_{{{n}}}$ for ${body}$.",
        f"Compute ${symbol}_{{{n}}}$ from ${body}$.",
        f"Determine ${symbol}_{{{n}}}$ using ${body}$.",
        f"Return ${symbol}_{{{n}}}$ for ${body}$.",
    ))


@GeneratorRegistry.register("arith_seq", override=True)
class ResidualArithSeqGenerator(ProblemGenerator):
    @property
    def stage(self) -> str:
        return "6.15.1"

    @property
    def domain(self) -> Domain:
        return Domain.ALGEBRA

    @property
    def problem_types(self) -> List[str]:
        return ["arith_find_term_positive", "arith_find_term_negative_d", "arith_find_d", "arith_find_n", "arith_boundary_values"]

    def generate(self, problem_type: Optional[str] = None, difficulty: float = 0.5, _rng=None, **kwargs) -> Problem:
        rng = _rng if _rng is not None else random.Random()
        problem_type = _rseq_select(rng, problem_type, self.problem_types)
        a1 = rng.choice([0, 1, 9, 10, 99]) if "boundary" in problem_type else rng.randint(-10, 20)
        d = -rng.choice([1, 9, 10]) if "negative" in problem_type else rng.choice([1, 2, 9, 10])
        n = rng.choice([9, 10, 99]) if "boundary" in problem_type else rng.randint(5, 15)
        an = a1 + (n - 1) * d
        terms = ", ".join(_rseq_fmt(a1 + i * d) for i in range(4))
        if problem_type == "arith_find_d":
            question = rng.choice((
                f"Find $d$ if $a_1={_rseq_fmt(a1)}$ and $a_{{{n}}}={_rseq_fmt(an)}$.",
                f"Compute the common difference from $a_1={_rseq_fmt(a1)}$, $a_{{{n}}}={_rseq_fmt(an)}$.",
            ))
            steps = (
                _rseq_step(f"a_{{{n}}} = a_1 {SCRATCH_PLUS} ({n} {SCRATCH_MINUS} 1)d", f"formula_{problem_type}"),
                _rseq_step(f"{_rseq_fmt(an)} = {_rseq_fmt(a1)} {SCRATCH_PLUS} {_rseq_fmt(n - 1)}d", f"substitute_{problem_type}"),
                _rseq_step(f"d = ({_rseq_fmt(an)} {SCRATCH_MINUS} {_rseq_fmt(a1)})/{_rseq_fmt(n - 1)}", f"divide_{problem_type}"),
                _rseq_step(f"d = {_rseq_fmt(d)}", f"result_{problem_type}"),
            )
            answer, numeric = _rseq_fmt(d), float(d)
        elif problem_type == "arith_find_n":
            question = rng.choice((
                f"Find $n$ if $a_1={_rseq_fmt(a1)}$, $d={_rseq_fmt(d)}$, $a_n={_rseq_fmt(an)}$.",
                f"Locate the index $n$ with $a_1={_rseq_fmt(a1)}$, $d={_rseq_fmt(d)}$, $a_n={_rseq_fmt(an)}$.",
            ))
            steps = (
                _rseq_step(f"{_rseq_fmt(an)} = {_rseq_fmt(a1)} {SCRATCH_PLUS} (n {SCRATCH_MINUS} 1){_rseq_fmt(d)}", f"formula_{problem_type}"),
                _rseq_step(f"n {SCRATCH_MINUS} 1 = ({_rseq_fmt(an)} {SCRATCH_MINUS} {_rseq_fmt(a1)})/{_rseq_fmt(d)}", f"divide_{problem_type}"),
                _rseq_step(f"n = {_rseq_fmt(n)}", f"result_{problem_type}"),
            )
            answer, numeric = _rseq_fmt(n), float(n)
        else:
            question = _rseq_question(rng, "a", n, f"{terms}, ...")
            steps = (
                _rseq_step(f"d = {_rseq_fmt(a1 + d)} {SCRATCH_MINUS} {_rseq_fmt(a1)} = {_rseq_fmt(d)}", f"difference_{problem_type}"),
                _rseq_step(f"a_{{{n}}} = {_rseq_fmt(a1)} {SCRATCH_PLUS} ({_rseq_fmt(n)} {SCRATCH_MINUS} 1){_rseq_fmt(d)}", f"formula_{problem_type}"),
                _rseq_step(f"a_{{{n}}} = {_rseq_fmt(an)}", f"result_{problem_type}"),
            )
            answer, numeric = _rseq_fmt(an), float(an)
        return Problem(question, steps, answer, self.stage, self.domain, problem_type, difficulty, numeric_answer=numeric)

    def generate_reasoning(self, problem_data):
        return ()


@GeneratorRegistry.register("geom_seq", override=True)
class ResidualGeomSeqGenerator(ProblemGenerator):
    @property
    def stage(self) -> str:
        return "6.15.3"

    @property
    def domain(self) -> Domain:
        return Domain.ALGEBRA

    @property
    def problem_types(self) -> List[str]:
        return ["geom_find_term_positive", "geom_find_term_negative_ratio", "geom_find_ratio", "geom_ratio_one", "geom_boundary_values"]

    def generate(self, problem_type: Optional[str] = None, difficulty: float = 0.5, _rng=None, **kwargs) -> Problem:
        rng = _rng if _rng is not None else random.Random()
        problem_type = _rseq_select(rng, problem_type, self.problem_types)
        a1 = rng.choice([1, 9, 10, 99]) if "boundary" in problem_type else rng.randint(1, 5)
        r = 1 if problem_type == "geom_ratio_one" else (-rng.choice([2, 3]) if "negative" in problem_type else rng.choice([2, 3, 10]))
        n = rng.choice([4, 5, 9, 10]) if "boundary" in problem_type else rng.randint(4, 7)
        an = a1 * (r ** (n - 1))
        terms = ", ".join(_rseq_fmt(a1 * (r ** i)) for i in range(min(4, n)))
        if problem_type == "geom_find_ratio":
            question = rng.choice((
                f"Find $r$ if $a_1={_rseq_fmt(a1)}$ and $a_{{{n}}}={_rseq_fmt(an)}$.",
                f"Compute the common ratio from $a_1={_rseq_fmt(a1)}$, $a_{{{n}}}={_rseq_fmt(an)}$.",
            ))
            steps = (
                _rseq_step(f"a_{{{n}}} = a_1r^{{{n - 1}}}", f"formula_{problem_type}"),
                _rseq_step(f"r^{{{n - 1}}} = {_rseq_fmt(an)}/{_rseq_fmt(a1)}", f"divide_{problem_type}"),
                _rseq_step(f"r = {_rseq_fmt(r)}", f"root_{problem_type}"),
            )
            answer, numeric = _rseq_fmt(r), float(r)
        else:
            question = _rseq_question(rng, "a", n, f"{terms}, ...")
            steps = (
                _rseq_step(f"r = {_rseq_fmt(a1 * r)}/{_rseq_fmt(a1)} = {_rseq_fmt(r)}", f"ratio_{problem_type}"),
                _rseq_step(f"a_{{{n}}} = {_rseq_fmt(a1)} {SCRATCH_TIMES} ({_rseq_fmt(r)})^{_rseq_fmt(n - 1)}", f"formula_{problem_type}"),
                _rseq_step(f"a_{{{n}}} = {_rseq_fmt(an)}", f"result_{problem_type}"),
            )
            answer, numeric = _rseq_fmt(an), float(an)
        return Problem(question, steps, answer, self.stage, self.domain, problem_type, difficulty, numeric_answer=numeric)

    def generate_reasoning(self, problem_data):
        return ()


@GeneratorRegistry.register("sequence_fibonacci_10j")
class FibonacciSequenceGenerator(ProblemGenerator):
    """
    Generator for Fibonacci sequence problems (Stage 10.10).

    Produces problems like:
    - "Find the 7th Fibonacci number" with answer "13"
    - "Find F_10" with answer "55"

    Generates by: computing Fibonacci numbers.
    """

    @property
    def stage(self) -> str:
        return -2  # DEPRECATED: old Stage 10 moved out of active curriculum

    @property
    def domain(self) -> Domain:
        return Domain.ALGEBRA

    @property
    def problem_types(self) -> List[str]:
        return [
            "find_term",
        ]

    def generate(
        self,
        problem_type: Optional[str] = None,
        difficulty: float = 0.5,
        **kwargs,
    ) -> Problem:
        """Generate a Fibonacci sequence problem."""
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

        fib = self._fibonacci(n)

        problem_data = {
            "n": n,
            "fib": fib,
            "problem_type": problem_type,
        }
        steps = self.generate_reasoning(problem_data)

        question = f"{{{{FIND_QUERY}}}} $F_{{{n}}}$ where $F_1=1$, $F_2=1$, $F_k=F_{{k-1}}+F_{{k-2}}$."

        return Problem(
            question_template=question,
            steps=steps,
            answer=str(fib),
            stage=self.stage,
            domain=self.domain,
            problem_type=problem_type,
            difficulty=difficulty,
            spin_slots={"FIND_QUERY": "FIND_QUERY"},
            numeric_answer=float(fib),
        )

    def _fibonacci(self, n: int) -> int:
        """Compute nth Fibonacci number (F_1 = 1, F_2 = 1)."""
        if n <= 1:
            return 1
        a, b = 1, 1
        for _ in range(2, n):
            a, b = b, a + b
        return b

    def get_difficulty_params(self, difficulty: float) -> Dict[str, Any]:
        return {
            "n_min": 6,
            "n_max": 8 + int(difficulty * 4),
        }

    def generate_reasoning(
        self,
        problem_data: Dict[str, Any],
    ) -> Tuple[ReasoningStep, ...]:
        n = problem_data["n"]
        fib = problem_data["fib"]

        fibs = [self._fibonacci(i) for i in range(1, n + 1)]

        steps = [
            ReasoningStep(
                content=f"$F_{{{n}}}$",
                operation="setup",
            ),
        ]

        for i in range(1, min(n + 1, 6)):
            if i <= 2:
                steps.append(ReasoningStep(
                    content=f"$F_{{{i}}} = 1$",
                    operation="base_case",
                ))
            elif i >= 3:
                steps.append(ReasoningStep(
                    content=f"$F_{{{i}}} = F_{{{i-1}}} + F_{{{i-2}}} = {fibs[i-2]} + {fibs[i-3]} = {fibs[i-1]}$",
                    operation="compute",
                ))

        if n > 6:
            steps.append(ReasoningStep(
                content=f"$\\dots$",
                operation="continue",
            ))

        steps.append(ReasoningStep(
            content=f"$F_{{{n}}} = {fib}$",
            operation="result",
        ))

        return tuple(steps)
