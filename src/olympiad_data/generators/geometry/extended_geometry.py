"""Extended geometry generators (mensuration + coordinate distance).

The problems stay in exact arithmetic (`Fraction`, `\\pi`-multiples, surds left
symbolic) so answers remain stable for training and grading.

**All three generators here are on the `-2` quarantine sentinel** -- registered
but not named by any curriculum stage. What survives here survives on purpose:
each teaches content the LIVE curriculum does not.

D-17 (2026-08-01) removed five siblings that WERE superseded, rather than
repairing question templates nothing trains on:

| deleted | superseded by |
|---|---|
| `circle_area_circumference_9f` | `formula_sub_pi` 5.9.3 (`A=\\pi r^2`, `C=2\\pi r`) |
| `circle_arc_sector_9g` | `arc_length_radians_63_3` / `sector_area_radians_63_4` (+10.10, 10.13), which teach the same skill in radians and more broadly |
| `line_equations_9k` | `slope_from_points` 5.10.1 .. `parallel_perpendicular` 5.10.4, plus `coordinate_line_intersection_11_4` -- a strict superset |
| `geo_transformation_9l` | `reflection_rotation_11_6` (superset: adds `y=x`, more angles) + `vector_matrix_geometry_bridge_11_19` (`Q=P+v` translation) |
| `circle_equation_9m` | `coordinate_set_notation_bridge_11_17` `locus_circle` -- and note the deleted generator never did the hard direction (completing the square from `x^2+y^2+Dx+Ey+F=0`), which remains a corpus-wide gap that deleting this does not create |

What these three still uniquely cover, verified against every live (stage != -2)
generator on 2026-08-01:

- `volume_3d_9h` -- **cone volume `V=(1/3)\\pi r^2 h`**. The only live cone content
  (`sphere_cone_calculus_geometry_64_11`) hits the `degenerate_cone` case with
  `h=0`, returning 0 without exercising the formula.
- `surface_area_9i` -- **cube and rectangular-prism surface area**. No live
  generator carries ANY surface-area formula; `formula_substitution.py` holds
  volume/area/perimeter only.
- `distance_point_line_9j` -- **point-to-LINE distance**
  `|Ax_0+By_0+C|/\\sqrt{A^2+B^2}`. Live coordinate work covers point-to-POINT
  distance and midpoint (11.17, 11.4); no generator and no atom in
  `configs/atoms/` addresses point-to-line at all.

Their `{{SLOT}}` names are now registered banks, so they no longer ship literal
markers if graduated. **They are slot-clean, not graduation-ready**: they
predate the canonical trace DSL (`given:`/`goal:`/`use:`/`check:`) and have no
certification oracle.
"""

from __future__ import annotations

import math
import random
from fractions import Fraction
from typing import Dict, List, Optional, Tuple

from olympiad_data.generators.base import (
    Domain,
    Problem,
    ProblemGenerator,
    ReasoningStep,
)
from olympiad_data.generators.registry import GeneratorRegistry


def _step(content: str, operation: str) -> ReasoningStep:
    return ReasoningStep(content=content, operation=operation)


def _format_fraction(value: Fraction) -> str:
    if value.denominator == 1:
        return str(value.numerator)
    return rf"\frac{{{value.numerator}}}{{{value.denominator}}}"


def _format_pi_multiple(value: Fraction) -> str:
    if value == 0:
        return "0"
    coeff = _format_fraction(value)
    return r"\pi" if coeff == "1" else rf"{coeff}\pi"


def _format_ax_by_c(a: int, b: int, c: int) -> str:
    parts = []
    for idx, (coeff, var) in enumerate(((a, "x"), (b, "y"))):
        if coeff == 0:
            continue
        abs_coeff = abs(coeff)
        coeff_text = "" if abs_coeff == 1 else str(abs_coeff)
        term = f"{coeff_text}{var}"
        if idx == 0 or not parts:
            parts.append(term if coeff > 0 else f"-{term}")
        else:
            parts.append(f"+ {term}" if coeff > 0 else f"- {term}")

    left = " ".join(parts) if parts else "0"
    if c == 0:
        return f"{left}=0"
    return f"{left} + {c}=0" if c > 0 else f"{left} - {abs(c)}=0"


@GeneratorRegistry.register("volume_3d_9h")
class Volume3DGenerator(ProblemGenerator):
    @property
    def stage(self) -> int:
        return -2  # DEPRECATED: use staged geometry generators

    @property
    def domain(self) -> Domain:
        return Domain.GEOMETRY

    @property
    def problem_types(self) -> List[str]:
        return ["cylinder", "cone", "sphere"]

    def generate(
        self,
        problem_type: Optional[str] = None,
        difficulty: float = 0.5,
        *,
        max_digits: Optional[int] = None,
        min_digits: Optional[int] = None,
        **kwargs,
    ) -> Problem:
        rng = kwargs.get("_rng", random)
        problem_type = problem_type or rng.choice(self.problem_types)

        if problem_type == "sphere":
            r = rng.randint(2, 5)
            coeff = Fraction(4 * r ** 3, 3)
            question = f"{{{{GEOMETRY_FIND_QUERY}}}} the volume of a sphere with radius ${r}$."
            data = {"problem_type": problem_type, "r": r, "coeff": coeff}
        else:
            r = rng.randint(2, 5 + int(difficulty * 2))
            h = rng.choice([3, 6, 9, 12]) if problem_type == "cone" else rng.randint(2, 8 + int(difficulty * 2))
            if problem_type == "cylinder":
                coeff = Fraction(r * r * h, 1)
                question = f"{{{{GEOMETRY_FIND_QUERY}}}} the volume of a cylinder with radius ${r}$ and height ${h}$."
            else:
                coeff = Fraction(r * r * h, 3)
                question = f"{{{{GEOMETRY_FIND_QUERY}}}} the volume of a cone with radius ${r}$ and height ${h}$."
            data = {"problem_type": problem_type, "r": r, "h": h, "coeff": coeff}

        return Problem(
            question_template=question,
            steps=self.generate_reasoning(data),
            answer=_format_pi_multiple(coeff),
            stage=self.stage,
            domain=self.domain,
            problem_type=problem_type,
            difficulty=difficulty,
            spin_slots={"GEOMETRY_FIND_QUERY": "GEOMETRY_FIND_QUERY"},
            numeric_answer=float(coeff),
        )

    def generate_reasoning(self, problem_data: Dict) -> Tuple[ReasoningStep, ...]:
        problem_type = problem_data["problem_type"]
        r = problem_data["r"]
        coeff = problem_data["coeff"]
        if problem_type == "cylinder":
            h = problem_data["h"]
            return (
                _step(r"$V=\pi r^2 h$", "formula"),
                _step(rf"$V=\pi\cdot {r}^2\cdot {h}$", "substitute"),
                _step(rf"$V={_format_pi_multiple(coeff)}$", "result"),
            )
        if problem_type == "cone":
            h = problem_data["h"]
            return (
                _step(r"$V=\frac13\pi r^2 h$", "formula"),
                _step(rf"$V=\frac13\pi\cdot {r}^2\cdot {h}$", "substitute"),
                _step(rf"$V={_format_pi_multiple(coeff)}$", "result"),
            )
        return (
            _step(r"$V=\frac43\pi r^3$", "formula"),
            _step(rf"$V=\frac43\pi\cdot {r}^3$", "substitute"),
            _step(rf"$V={_format_pi_multiple(coeff)}$", "result"),
        )


@GeneratorRegistry.register("surface_area_9i")
class SurfaceAreaGenerator(ProblemGenerator):
    @property
    def stage(self) -> int:
        return -2  # DEPRECATED: use staged geometry generators

    @property
    def domain(self) -> Domain:
        return Domain.GEOMETRY

    @property
    def problem_types(self) -> List[str]:
        return ["cube", "rectangular_prism"]

    def generate(
        self,
        problem_type: Optional[str] = None,
        difficulty: float = 0.5,
        *,
        max_digits: Optional[int] = None,
        min_digits: Optional[int] = None,
        **kwargs,
    ) -> Problem:
        rng = kwargs.get("_rng", random)
        problem_type = problem_type or rng.choice(self.problem_types)

        if problem_type == "cube":
            s = rng.randint(2, 7 + int(difficulty * 3))
            total = 6 * s * s
            question = f"{{{{GEOMETRY_FIND_QUERY}}}} the surface area of a cube with side ${s}$."
            data = {"problem_type": problem_type, "s": s, "total": total}
        else:
            l = rng.randint(2, 6)
            w = rng.randint(2, 6)
            h = rng.randint(2, 6)
            total = 2 * (l * w + l * h + w * h)
            question = f"{{{{GEOMETRY_FIND_QUERY}}}} the surface area of a rectangular prism with dimensions ${l}\\times{w}\\times{h}$."
            data = {"problem_type": problem_type, "l": l, "w": w, "h": h, "total": total}

        return Problem(
            question_template=question,
            steps=self.generate_reasoning(data),
            answer=str(total),
            stage=self.stage,
            domain=self.domain,
            problem_type=problem_type,
            difficulty=difficulty,
            spin_slots={"GEOMETRY_FIND_QUERY": "GEOMETRY_FIND_QUERY"},
            numeric_answer=float(total),
        )

    def generate_reasoning(self, problem_data: Dict) -> Tuple[ReasoningStep, ...]:
        if problem_data["problem_type"] == "cube":
            s = problem_data["s"]
            total = problem_data["total"]
            return (
                _step(r"$SA=6s^2$", "formula"),
                _step(rf"$SA=6\cdot {s}^2$", "substitute"),
                _step(rf"$SA={total}$", "result"),
            )

        l = problem_data["l"]
        w = problem_data["w"]
        h = problem_data["h"]
        total = problem_data["total"]
        return (
            _step(r"$SA=2(lw+lh+wh)$", "formula"),
            _step(rf"$SA=2({l}\cdot {w}+{l}\cdot {h}+{w}\cdot {h})$", "substitute"),
            _step(rf"$SA={total}$", "result"),
        )


@GeneratorRegistry.register("distance_point_line_9j")
class DistancePointLineGenerator(ProblemGenerator):
    @property
    def stage(self) -> int:
        return -2  # DEPRECATED: use staged geometry generators

    @property
    def domain(self) -> Domain:
        return Domain.GEOMETRY

    @property
    def problem_types(self) -> List[str]:
        return ["horizontal", "vertical", "diagonal"]

    def generate(
        self,
        problem_type: Optional[str] = None,
        difficulty: float = 0.5,
        *,
        max_digits: Optional[int] = None,
        min_digits: Optional[int] = None,
        **kwargs,
    ) -> Problem:
        rng = kwargs.get("_rng", random)
        problem_type = problem_type or rng.choice(self.problem_types)
        x0 = rng.randint(-4, 4)
        y0 = rng.randint(-4, 4)

        if problem_type == "horizontal":
            c = rng.randint(-5, 5)
            value = abs(y0 - c)
            question = f"{{{{GEOMETRY_FIND_QUERY}}}} the distance from $({x0},{y0})$ to the line $y={c}$."
            data = {"problem_type": problem_type, "x0": x0, "y0": y0, "c": c, "answer": str(value)}
            numeric_answer = float(value)
        elif problem_type == "vertical":
            c = rng.randint(-5, 5)
            value = abs(x0 - c)
            question = f"{{{{GEOMETRY_FIND_QUERY}}}} the distance from $({x0},{y0})$ to the line $x={c}$."
            data = {"problem_type": problem_type, "x0": x0, "y0": y0, "c": c, "answer": str(value)}
            numeric_answer = float(value)
        else:
            c = rng.randint(-4, 4)
            numerator = abs(x0 - y0 + c)
            answer = "0" if numerator == 0 else rf"\frac{{{numerator}}}{{\sqrt{{2}}}}"
            question = f"{{{{GEOMETRY_FIND_QUERY}}}} the distance from $({x0},{y0})$ to the line ${_format_ax_by_c(1, -1, c)}$."
            data = {
                "problem_type": problem_type,
                "x0": x0,
                "y0": y0,
                "c": c,
                "numerator": numerator,
                "answer": answer,
            }
            numeric_answer = numerator / math.sqrt(2.0)

        return Problem(
            question_template=question,
            steps=self.generate_reasoning(data),
            answer=data["answer"],
            stage=self.stage,
            domain=self.domain,
            problem_type=problem_type,
            difficulty=difficulty,
            spin_slots={"GEOMETRY_FIND_QUERY": "GEOMETRY_FIND_QUERY"},
            numeric_answer=numeric_answer,
        )

    def generate_reasoning(self, problem_data: Dict) -> Tuple[ReasoningStep, ...]:
        x0 = problem_data["x0"]
        y0 = problem_data["y0"]
        if problem_data["problem_type"] == "horizontal":
            c = problem_data["c"]
            return (
                _step(r"$d=|y_0-c|$", "formula"),
                _step(rf"$d=|{y0}-{c}|$", "substitute"),
                _step(rf"$d={problem_data['answer']}$", "result"),
            )
        if problem_data["problem_type"] == "vertical":
            c = problem_data["c"]
            return (
                _step(r"$d=|x_0-c|$", "formula"),
                _step(rf"$d=|{x0}-{c}|$", "substitute"),
                _step(rf"$d={problem_data['answer']}$", "result"),
            )

        c = problem_data["c"]
        numerator = problem_data["numerator"]
        return (
            _step(r"$d=\frac{|Ax_0+By_0+C|}{\sqrt{A^2+B^2}}$", "formula"),
            _step(rf"$A=1,\ B=-1,\ C={c}$", "identify"),
            _step(
                rf"$d=\frac{{|{x0} - {y0} {'+' if c >= 0 else '-'} {abs(c)}|}}{{\sqrt{{2}}}}=\frac{{{numerator}}}{{\sqrt{{2}}}}$",
                "result",
            ),
        )

