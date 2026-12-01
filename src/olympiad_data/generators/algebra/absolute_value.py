"""
Absolute value generators for Stage 6 (Algebra).

This module provides generators for:
- Absolute value equations: |ax + b| = c (6.10)
- Absolute value inequalities: |ax + b| < c (6.11)

All problems generate by picking answer first, then constructing problem.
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
from olympiad_data.core.symbol_spin import SCRATCH_MINUS


# Both generators in this module render `|x - centre|` and signed numerals into
# their traces, and both got it wrong in their own way before 2026-08-01 (6.10
# printed `x + -3`, 6.11 printed `x + 0`). Keeping one copy is what stops the two
# from drifting apart again.

def _num(value: int) -> str:
    """A signed integer in canonical trace notation (UTF-8 minus, not ASCII)."""
    return f"{SCRATCH_MINUS}{-value}" if value < 0 else f"{value}"


def _plus(value: int) -> str:
    """A signed term appended to an expression: ` + 3`, ` − 3`, or nothing at 0.

    6.10's centre is drawn from a symmetric range, so every one of these has to
    survive a NEGATIVE centre; string-concatenating `+ {centre}` is how the
    module used to print `x + -3`.
    """
    if value == 0:
        return ""
    return f" + {value}" if value > 0 else f" {SCRATCH_MINUS} {-value}"


def _centred(centre: int) -> str:
    """`x` shifted by `centre`, as it appears inside the bars."""
    return f"x{_plus(-centre)}"


@GeneratorRegistry.register("absolute_value_eq_6j")
class AbsoluteValueEquationGenerator(ProblemGenerator):
    """
    Generator for absolute value equation problems (Stage 6.10).

    Produces problems like:
    - "Solve $|x - 3| = 5$" with answer "x = 8 or x = -2"
    - "Solve $|2x + 1| = 7$" with answer "x = 3 or x = -4"

    Generates by: pick x values, construct absolute value equation.
    """

    @property
    def stage(self) -> str:
        return "6.10"

    @property
    def domain(self) -> Domain:
        return Domain.ALGEBRA

    @property
    def problem_types(self) -> List[str]:
        return [
            "abs_eq",
        ]

    def generate(
        self,
        problem_type: Optional[str] = None,
        difficulty: float = 0.5,
        **kwargs,
    ) -> Problem:
        """Generate an absolute value equation problem."""
        params = self.get_difficulty_params(difficulty)

        # The rng must be resolved BEFORE the lane is chosen. Until 2026-08-01 the
        # lane came from the GLOBAL `random` module while everything after it came
        # from `_rng`, so `generate(_rng=random.Random(seed))` was only partly
        # seeded: the same seed drew a different lane on every run. That makes a
        # shard non-reproducible from its seed and makes any seeded audit of this
        # stage flaky in its lane mix.
        rng = kwargs.get("_rng", random)

        if problem_type is None:
            problem_type = rng.choice(self.problem_types)

        # Construct from center/radius so the equation and its stated roots are exact.
        # (Previously c and b were //2-truncated from an independent (x1, x2) pair; for
        # opposite-parity endpoints that corrupted b,c and made |x+b|=c inconsistent with
        # the reported roots — a WRONG answer.) |x - center| = c has roots center ± c.
        center = rng.randint(-params["x_max"], params["x_max"])
        c = rng.randint(1, params["x_max"])
        a = 1
        b = -center
        x1_sol = center + c
        x2_sol = center - c

        if x1_sol == x2_sol:
            answer = f"x = {x1_sol}"
        else:
            answer = f"x = {x1_sol} \\text{{ or }} x = {x2_sol}"

        problem_data = {
            "a": a,
            "b": b,
            "c": c,
            "x1": x1_sol,
            "x2": x2_sol,
            "answer": answer,
            "problem_type": problem_type,
        }
        steps = self.generate_reasoning(problem_data)

        if center == 0:
            equation = f"|x| = {c}"
        elif center > 0:
            equation = f"|x - {center}| = {c}"
        else:
            equation = f"|x + {-center}| = {c}"

        question = f"{{{{SOLVE_QUERY}}}} ${equation}$?"

        return Problem(
            question_template=question,
            steps=steps,
            answer=answer,
            stage=self.stage,
            domain=self.domain,
            problem_type=problem_type,
            difficulty=difficulty,
            spin_slots={"SOLVE_QUERY": "SOLVE_QUERY"},
            numeric_answer=float(x1_sol),
        )

    def get_difficulty_params(self, difficulty: float) -> Dict[str, Any]:
        return {
            "x_min": 2,
            "x_max": 4 + int(difficulty * 4),
        }

    def generate_reasoning(
        self,
        problem_data: Dict[str, Any],
    ) -> Tuple[ReasoningStep, ...]:
        b = problem_data["b"]
        c = problem_data["c"]
        x1 = problem_data["x1"]
        x2 = problem_data["x2"]

        centre = -b
        inner = _centred(centre)
        isolate = centre != 0
        result = f"x = {_num(x1)} \\quad or \\quad x = {_num(x2)}"

        # Until 2026-08-01 the `solve`, `simplify` and `result` lines all rendered
        # the SAME pair of roots (c-b == x1 and -c-b == x2 identically), so three of
        # the five lines were restatements -- ceremony, in a stage whose whole job is
        # the two-branch split. Only the isolation step does real work, and only when
        # the centre is nonzero.
        steps = [ReasoningStep(content=f"$|{inner}| = {c}$", operation="setup")]

        steps.append(ReasoningStep(
            content=(f"${inner} = {c}$ \\quad or \\quad ${inner} = {SCRATCH_MINUS}{c}$"
                     if isolate else f"${result}$"),
            operation="split",
            justification="|u| = c => u = c or u = -c",
        ))

        if isolate:
            steps.append(ReasoningStep(
                content=(f"$x = {c}{_plus(centre)}$ \\quad or \\quad "
                         f"$x = {SCRATCH_MINUS}{c}{_plus(centre)}$"),
                operation="isolate",
                justification="add the centre back to both branches",
            ))
            steps.append(ReasoningStep(content=f"${result}$", operation="result"))

        # Substituting each root back into the original equation verifies it.
        def _at(value: int) -> str:
            return f"|{_num(value)}{_plus(-centre)}| = {c}"

        steps.append(ReasoningStep(
            content=f"${_at(x1)}$, ${_at(x2)}$",
            operation="check",
        ))

        return tuple(steps)


# ---------------------------------------------------------------------------
# Stage 6.12.2 / 6.12.3 -- absolute value
# ---------------------------------------------------------------------------
#
# Both substages were literal lookup tables: an eight-entry `cases` dict mapping
# each name to a fully written-out question, answer and split line. 2,000 seeds
# produced those same eight problems, and the `_b` registration reproduced `_a`
# byte-for-byte. The shape name still selects the procedure -- and is stated in
# the question, as the pretraining contract requires -- but the centre, the
# radius and the coefficient are now drawn.

_STAGE6_ABSOLUTE_TYPES = {
    "6.12.2": (
        "zero_radius",             # lane a
        "center_zero",             # lane b
        "integer_center",          # lane a
        "negative_center",         # lane b
        "minus_one_coefficient",   # lane a
        "scaled_coefficient",      # lane b
        "decimal_center",          # lane a
        "fraction_center",         # lane b
    ),
    "6.12.3": (
        "less_than_center_zero",     # lane a
        "less_than_shift",           # lane b
        "leq_shift",                 # lane a
        "greater_than_shift",        # lane b
        "geq_shift",                 # lane a
        "greater_than_center_zero",  # lane b
    ),
}

# Denominators kept prime, and numerators kept off their multiples, so a
# fraction-centred instance never needs an undisclosed reduction step.
_FRACTION_DENOMINATORS = (3, 5, 7, 11)


def _roots_answer(high, low) -> str:
    return f"x = {high} \\text{{ or }} x = {low}"


def _tenths(value: int) -> str:
    """`value/10` with exactly one decimal place, sign handled explicitly."""
    sign = "-" if value < 0 else ""
    magnitude = abs(value)
    return f"{sign}{magnitude // 10}.{magnitude % 10}"


def _over(numerator: int, denominator: int) -> str:
    return f"{numerator}/{denominator}"


class _Stage6AbsoluteValueDiversityGenerator(ProblemGenerator):
    """Stage 6.12.2 (equations) and 6.12.3 (inequalities).

    `_lane` splits each substage's shapes across its two registrations; the
    stage still sees all of them because `ShardManager` picks a generator per
    SAMPLE (`rng.choice(generators)`), not once per shard.
    """

    _stage_id = "6.12.2"
    _lane = "a"

    @property
    def stage(self) -> str:
        return self._stage_id

    @property
    def domain(self) -> Domain:
        return Domain.ALGEBRA

    @property
    def problem_types(self) -> List[str]:
        types = _STAGE6_ABSOLUTE_TYPES[self._stage_id]
        return list(types[0 if self._lane == "a" else 1::2])

    def generate_reasoning(self, problem_data: Dict[str, Any]) -> Tuple[ReasoningStep, ...]:
        steps = problem_data.get("steps")
        if steps is None:
            raise ValueError("Stage 6 absolute-value diversity reasoning requires precomputed steps")
        return tuple(steps)

    def generate(self, problem_type: Optional[str] = None, difficulty: float = 0.5, **kwargs) -> Problem:
        rng = kwargs.get("_rng", random)
        problem_type = problem_type or rng.choice(self.problem_types)
        builder = getattr(self, f"_build_{problem_type}", None)
        if builder is None:
            raise ValueError(
                f"{type(self).__name__} ({self._stage_id}, lane {self._lane}) has no "
                f"shape named {problem_type!r}; it serves {self.problem_types}"
            )
        question, answer, steps = builder(rng)
        return Problem(
            question_template=question,
            steps=tuple(steps),
            answer=answer,
            stage=self.stage,
            domain=self.domain,
            problem_type=problem_type,
            difficulty=difficulty,
            spin_slots={},
            symbolic_answer=answer,
        )

    # -- 6.12.2 equations, lane a -------------------------------------------

    def _build_zero_radius(self, rng):
        centre = rng.randint(1, 999)
        return (
            f"Solve absolute-equation-zero-radius $|x - {centre}| = 0$",
            f"x = {centre}",
            (
                ReasoningStep(f"$|x{SCRATCH_MINUS}{centre}|=0$", "setup"),
                ReasoningStep(f"$x{SCRATCH_MINUS}{centre}=0$", "split"),
                ReasoningStep(f"$x={centre}$", "result"),
            ),
        )

    def _build_integer_center(self, rng):
        centre = rng.randint(1, 999)
        radius = rng.randint(1, 99)
        return (
            f"Solve absolute-equation-integer-center $|x - {centre}| = {radius}$",
            _roots_answer(centre + radius, centre - radius),
            (
                ReasoningStep(f"$|x{SCRATCH_MINUS}{centre}|={radius}$", "setup"),
                ReasoningStep(f"$x{SCRATCH_MINUS}{centre}=\\pm{radius}$", "split"),
                ReasoningStep(f"$x={centre}\\pm{radius}$", "isolate"),
                ReasoningStep(
                    f"$x={_num(centre + radius)}\\lor x={_num(centre - radius)}$", "result"
                ),
            ),
        )

    def _build_minus_one_coefficient(self, rng):
        centre = rng.randint(1, 999)
        radius = rng.randint(1, 99)
        return (
            f"Solve absolute-equation-minus-one-coefficient $|-x + {centre}| = {radius}$",
            _roots_answer(centre + radius, centre - radius),
            (
                ReasoningStep(f"$|{SCRATCH_MINUS}x+{centre}|={radius}$", "setup"),
                ReasoningStep(f"${SCRATCH_MINUS}x+{centre}=\\pm{radius}$", "split"),
                ReasoningStep(f"$x={centre}\\mp{radius}$", "isolate"),
                ReasoningStep(
                    f"$x={_num(centre + radius)}\\lor x={_num(centre - radius)}$", "result"
                ),
            ),
        )

    def _build_decimal_center(self, rng):
        centre = rng.randrange(11, 10000)
        if centre % 10 == 0:
            centre += 1
        radius = rng.randrange(1, 1000)
        if radius % 10 == 0:
            radius += 1
        return (
            f"Solve absolute-equation-decimal-center "
            f"$|x - {_tenths(centre)}| = {_tenths(radius)}$",
            _roots_answer(_tenths(centre + radius), _tenths(centre - radius)),
            (
                ReasoningStep(
                    f"$|x{SCRATCH_MINUS}{_tenths(centre)}|={_tenths(radius)}$", "setup"
                ),
                ReasoningStep(
                    f"$x{SCRATCH_MINUS}{_tenths(centre)}=\\pm{_tenths(radius)}$", "split"
                ),
                ReasoningStep(f"$x={_tenths(centre)}\\pm{_tenths(radius)}$", "isolate"),
                ReasoningStep(
                    f"$x={_tenths(centre + radius).replace('-', SCRATCH_MINUS)}"
                    f"\\lor x={_tenths(centre - radius).replace('-', SCRATCH_MINUS)}$",
                    "result",
                ),
            ),
        )

    # -- 6.12.2 equations, lane b -------------------------------------------

    def _build_center_zero(self, rng):
        radius = rng.randint(1, 999)
        return (
            f"Solve absolute-equation-center-zero $|x| = {radius}$",
            _roots_answer(radius, -radius),
            (
                ReasoningStep(f"$|x|={radius}$", "setup"),
                ReasoningStep(f"$x=\\pm{radius}$", "split"),
                ReasoningStep(f"$x={radius}\\lor x={_num(-radius)}$", "result"),
            ),
        )

    def _build_negative_center(self, rng):
        shift = rng.randint(1, 999)
        radius = rng.randint(1, 99)
        return (
            f"Solve absolute-equation-negative-center $|x + {shift}| = {radius}$",
            _roots_answer(-shift + radius, -shift - radius),
            (
                ReasoningStep(f"$|x+{shift}|={radius}$", "setup"),
                ReasoningStep(f"$x+{shift}=\\pm{radius}$", "split"),
                ReasoningStep(f"$x={_num(-shift)}\\pm{radius}$", "isolate"),
                ReasoningStep(
                    f"$x={_num(-shift + radius)}\\lor x={_num(-shift - radius)}$", "result"
                ),
            ),
        )

    def _build_scaled_coefficient(self, rng):
        """`|a x - b| = c`, built from the two roots so both stay integral."""
        coefficient = rng.randint(2, 12)
        midpoint = rng.randint(1, 99)
        spread = rng.randint(1, 49)
        shift = coefficient * midpoint
        radius = coefficient * spread
        high, low = midpoint + spread, midpoint - spread
        return (
            f"Solve absolute-equation-scaled-coefficient "
            f"$|{coefficient}x - {shift}| = {radius}$",
            _roots_answer(high, low),
            (
                ReasoningStep(
                    f"$|{coefficient}x{SCRATCH_MINUS}{shift}|={radius}$", "setup"
                ),
                ReasoningStep(
                    f"${coefficient}x{SCRATCH_MINUS}{shift}=\\pm{radius}$", "split"
                ),
                ReasoningStep(
                    f"${coefficient}x={shift + radius}\\lor {coefficient}x={_num(shift - radius)}$",
                    "isolate",
                ),
                ReasoningStep(f"$x={high}\\lor x={_num(low)}$", "result"),
            ),
        )

    def _build_fraction_center(self, rng):
        denominator = rng.choice(_FRACTION_DENOMINATORS)
        centre = rng.randint(1, 99)
        radius = rng.randint(1, 99)
        while (centre + radius) % denominator == 0 or (centre - radius) % denominator == 0 \
                or centre == radius:
            radius = radius % 99 + 1
        high, low = centre + radius, centre - radius
        return (
            f"Solve absolute-equation-fraction-center "
            f"$|x - {_over(centre, denominator)}| = {_over(radius, denominator)}$",
            _roots_answer(_over(high, denominator), _over(low, denominator)),
            (
                ReasoningStep(
                    f"$|x{SCRATCH_MINUS}{_over(centre, denominator)}|"
                    f"={_over(radius, denominator)}$",
                    "setup",
                ),
                ReasoningStep(
                    f"$x{SCRATCH_MINUS}{_over(centre, denominator)}"
                    f"=\\pm{_over(radius, denominator)}$",
                    "split",
                ),
                ReasoningStep(
                    f"$x={_over(centre, denominator)}\\pm{_over(radius, denominator)}$",
                    "isolate",
                ),
                ReasoningStep(
                    f"$x={_over(high, denominator)}"
                    f"\\lor x={_over(low, denominator).replace('-', SCRATCH_MINUS)}$",
                    "result",
                ),
            ),
        )

    # -- 6.12.3 inequalities -------------------------------------------------

    def _build_less_than_center_zero(self, rng):
        radius = rng.randint(1, 999)
        return (
            f"Solve absolute-inequality-less-than-center-zero $|x| < {radius}$",
            f"-{radius} < x < {radius}",
            (
                ReasoningStep(f"$|x|<{radius}$", "setup"),
                ReasoningStep(f"${SCRATCH_MINUS}{radius}<x<{radius}$", "split"),
            ),
        )

    def _build_greater_than_center_zero(self, rng):
        radius = rng.randint(1, 999)
        return (
            f"Solve absolute-inequality-greater-than-center-zero $|x| > {radius}$",
            f"x < -{radius} \\text{{ or }} x > {radius}",
            (
                ReasoningStep(f"$|x|>{radius}$", "setup"),
                ReasoningStep(
                    f"$x<{SCRATCH_MINUS}{radius}\\lor x>{radius}$", "split"
                ),
            ),
        )

    def _bounded_shift(self, rng, relation: str, name: str):
        """`|x - m| REL c` for the two "inside" relations (`<`, `\\leq`)."""
        centre = rng.randint(1, 999)
        radius = rng.randint(1, 99)
        low, high = centre - radius, centre + radius
        # `\leq` immediately followed by `x` is not a LaTeX relation, it is the
        # undefined control sequence `\leqx`. Digits terminate a command name;
        # letters do not.
        before_x = f"{relation} " if relation.startswith("\\") else relation
        return (
            f"Solve absolute-inequality-{name} $|x - {centre}| {relation} {radius}$",
            f"{low} {relation} x {relation} {high}",
            (
                ReasoningStep(f"$|x{SCRATCH_MINUS}{centre}|{relation}{radius}$", "setup"),
                ReasoningStep(
                    f"${SCRATCH_MINUS}{radius}{before_x}x{SCRATCH_MINUS}{centre}"
                    f"{relation}{radius}$",
                    "split",
                ),
                ReasoningStep(
                    f"${_num(low)}{before_x}x{relation}{_num(high)}$", "add_centre"
                ),
            ),
        )

    def _split_shift(self, rng, relation: str, name: str):
        """`|x - m| REL c` for the two "outside" relations (`>`, `\\geq`)."""
        flipped = {">": "<", "\\geq": "\\leq"}[relation]
        centre = rng.randint(1, 999)
        radius = rng.randint(1, 99)
        low, high = centre - radius, centre + radius
        return (
            f"Solve absolute-inequality-{name} $|x - {centre}| {relation} {radius}$",
            f"x {flipped} {low} \\text{{ or }} x {relation} {high}",
            (
                ReasoningStep(f"$|x{SCRATCH_MINUS}{centre}|{relation}{radius}$", "setup"),
                ReasoningStep(
                    f"$x{SCRATCH_MINUS}{centre}{flipped}{SCRATCH_MINUS}{radius}"
                    f"\\lor x{SCRATCH_MINUS}{centre}{relation}{radius}$",
                    "split",
                ),
                ReasoningStep(
                    f"$x{flipped}{_num(low)}\\lor x{relation}{_num(high)}$", "add_centre"
                ),
            ),
        )

    def _build_less_than_shift(self, rng):
        return self._bounded_shift(rng, "<", "less-than-shift")

    def _build_leq_shift(self, rng):
        return self._bounded_shift(rng, "\\leq", "leq-shift")

    def _build_greater_than_shift(self, rng):
        return self._split_shift(rng, ">", "greater-than-shift")

    def _build_geq_shift(self, rng):
        return self._split_shift(rng, "\\geq", "geq-shift")


def _register_abs_value_diversity() -> None:
    for stage_id in ("6.12.2", "6.12.3"):
        for lane in ("a", "b"):
            suffix = stage_id.replace(".", "_")
            cls = type(
                f"Stage6AbsoluteValueDiversity{lane.upper()}{suffix}",
                (_Stage6AbsoluteValueDiversityGenerator,),
                {"_stage_id": stage_id, "_lane": lane},
            )
            GeneratorRegistry.register(f"abs_value_diversity_{lane}_{suffix}")(cls)


_register_abs_value_diversity()


@GeneratorRegistry.register("absolute_value_ineq_6k")
class AbsoluteValueInequalityGenerator(ProblemGenerator):
    """
    Generator for absolute value inequality problems (Stage 6.11).

    Produces problems like:
    - "Solve $|x - 3| < 5$" with answer "-2 < x < 8"
    - "Solve $|x + 1| > 2$" with answer "x < -3 or x > 1"

    Generates by: pick solution range, construct absolute value inequality.
    """

    @property
    def stage(self) -> str:
        return "6.11"

    @property
    def domain(self) -> Domain:
        return Domain.ALGEBRA

    @property
    def problem_types(self) -> List[str]:
        return [
            "abs_ineq_lt",
            "abs_ineq_gt",
        ]

    def generate(
        self,
        problem_type: Optional[str] = None,
        difficulty: float = 0.5,
        **kwargs,
    ) -> Problem:
        """Generate an absolute value inequality problem."""
        params = self.get_difficulty_params(difficulty)

        # The rng must be resolved BEFORE the lane is chosen. Until 2026-08-01 the
        # lane came from the GLOBAL `random` module while everything after it came
        # from `_rng`, so `generate(_rng=random.Random(seed))` was only partly
        # seeded: the same seed drew a different lane on every run. That makes a
        # shard non-reproducible from its seed and makes any seeded audit of this
        # stage flaky in its lane mix.
        rng = kwargs.get("_rng", random)

        if problem_type is None:
            problem_type = rng.choice(self.problem_types)

        mid = rng.randint(params["mid_min"], params["mid_max"])
        spread = rng.randint(params["spread_min"], params["spread_max"])

        # |x - mid| ⋚ spread is centred at `mid` with radius `spread`, so the
        # boundary points are always mid ∓ spread. Both lanes share them.
        x1 = mid - spread
        x2 = mid + spread
        b = -mid
        c = spread

        if problem_type == "abs_ineq_lt":
            answer = f"{x1} < x < {x2}"
        else:
            answer = f"x < {x1} \\text{{ or }} x > {x2}"

        relation = "<" if problem_type == "abs_ineq_lt" else ">"
        # `mid == 0` is a legitimate draw and must not render as `|x + 0|`.
        equation = "|x|" if mid == 0 else f"|x - {mid}|"

        problem_data = {
            "mid": mid,
            "spread": spread,
            "x1": x1,
            "x2": x2,
            "b": b,
            "c": c,
            "relation": relation,
            "answer": answer,
            "problem_type": problem_type,
        }
        steps = self.generate_reasoning(problem_data)

        question = f"{{{{SOLVE_INEQUALITY_QUERY}}}} ${equation} {relation} {c}$"

        return Problem(
            question_template=question,
            steps=steps,
            answer=answer,
            stage=self.stage,
            domain=self.domain,
            problem_type=problem_type,
            difficulty=difficulty,
            spin_slots={"SOLVE_INEQUALITY_QUERY": "SOLVE_INEQUALITY_QUERY"},
            numeric_answer=float(x1),
        )

    def get_difficulty_params(self, difficulty: float) -> Dict[str, Any]:
        return {
            "mid_min": 0,
            "mid_max": 2 + int(difficulty * 4),
            "spread_min": 2,
            "spread_max": 3 + int(difficulty * 4),
        }

    def generate_reasoning(
        self,
        problem_data: Dict[str, Any],
    ) -> Tuple[ReasoningStep, ...]:
        mid = problem_data["mid"]
        c = problem_data["c"]
        x1 = problem_data["x1"]
        x2 = problem_data["x2"]
        relation = problem_data["relation"]
        answer = problem_data["answer"]
        problem_type = problem_data["problem_type"]

        # Canonical restatement: UTF-8 minus everywhere in the trace, ASCII in the
        # question and in `.answer` (the grader folds the dash variants -- see
        # core/text_norm.fold_dashes). Mixing the two glyphs INSIDE the trace is
        # what must not happen, so every numeral rendered here goes through `_num`.
        inner = _centred(mid)
        neg_c = f"{SCRATCH_MINUS}{c}"
        if problem_type == "abs_ineq_lt":
            result = f"{_num(x1)} < x < {_num(x2)}"
        else:
            result = f"x < {_num(x1)} \\text{{ or }} x > {_num(x2)}"
        # Isolating x means adding `mid` back to every part. At mid == 0 there is
        # nothing to isolate, and emitting `−5 + 0 < x < 5 + 0` would be a
        # do-nothing line; the question shows `|x|`, so the shorter shape is
        # determined by the question rather than drawn.
        isolate = mid != 0

        steps = [ReasoningStep(content=f"$|{inner}| {relation} {c}$", operation="setup")]

        if problem_type == "abs_ineq_lt":
            steps.append(ReasoningStep(
                content=f"${neg_c} < {inner} < {c}$" if isolate else f"${result}$",
                operation="convert",
                justification="|u| < c => -c < u < c",
            ))
            if isolate:
                steps.append(ReasoningStep(
                    content=f"${neg_c}{_plus(mid)} < x < {c}{_plus(mid)}$",
                    operation="isolate",
                    justification="add the centre back to every part",
                ))
        else:
            steps.append(ReasoningStep(
                content=(f"${inner} < {neg_c}$ \\quad or \\quad ${inner} > {c}$"
                         if isolate else f"${result}$"),
                operation="split",
                justification="|u| > c => u < -c or u > c",
            ))
            if isolate:
                steps.append(ReasoningStep(
                    content=f"$x < {neg_c}{_plus(mid)}$ \\quad or \\quad $x > {c}{_plus(mid)}$",
                    operation="isolate",
                    justification="add the centre back to both branches",
                ))
        # At mid == 0 the convert/split line already IS the solution set, so a
        # separate result line would restate it verbatim -- ceremony. Elsewhere the
        # isolate line still carries unevaluated sums, so the result line does work.
        if isolate:
            steps.append(ReasoningStep(content=f"${result}$", operation="result"))

        # Both boundary points satisfy |x − mid| = c, which is what makes them the
        # boundary. Checking them verifies the interval rather than restating it.
        def _at(value: int) -> str:
            return f"|{_num(value)}{_plus(-mid)}| = {c}"

        steps.append(ReasoningStep(
            content=f"${_at(x1)}$, ${_at(x2)}$",
            operation="check",
        ))

        return tuple(steps)
