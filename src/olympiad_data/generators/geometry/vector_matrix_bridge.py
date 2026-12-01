"""Stage 11.19 vector and matrix bridge for geometry."""

from __future__ import annotations

import random
from fractions import Fraction
from typing import List, Optional

from olympiad_data.core.types import Domain
from olympiad_data.generators.base import Problem, ProblemGenerator, ReasoningStep
from olympiad_data.generators.geometry.strategy_common import BORDERS, fmt_frac, fmt_int
from olympiad_data.generators.registry import GeneratorRegistry

__all__ = ["VectorMatrixGeometryBridgeGenerator"]


def _step(content: str, operation: str) -> ReasoningStep:
    return ReasoningStep(content=f"${content}$", operation=operation)


# problem_type -> (goal quantity, rule key); see coordinate_notation_bridge.py.
# Before 2026-09-04 the header was `given: vector_matrix_payload` / `goal:
# <problem_type>` / `use: vector_matrix_geometry_bridge` (the registry name).
_HEADERS: dict[str, tuple[str, str]] = {
    "vector_displacement": ("Q", "vector_translation"),
    "dot_perpendicular": ("u⊥v", "dot_product"),
    "norm_compute": ("len(v)", "vector_norm"),
    "projection_exact": ("p_v(u)", "vector_projection"),
    "projection_zero_reject": ("p_v(u)", "vector_projection"),
    "determinant_orientation": ("sgn(det)", "determinant"),
    "matrix_transform": ("Mv", "matrix_vector_product"),
    "rotation_matrix_quadrant": ("R(x,y)", "rotation_matrix"),
    "inverse_matrix_gate": ("M^{-1}", "determinant"),
    "parametric_line_point": ("L(t)", "parametric_line"),
    "cauchy_schwarz_check": ("(u·v)²≤|u|²|v|²", "cauchy_schwarz"),
    "cauchy_schwarz_equality": ("CS_eq", "cauchy_schwarz"),
}


def _problem(
    *,
    question: str,
    steps: tuple[ReasoningStep, ...],
    answer: str,
    stage: str,
    problem_type: str,
    numeric_answer: float | None = None,
) -> Problem:
    goal, rule = _HEADERS[problem_type]
    header = (
        ReasoningStep(content="given: P0", operation="given"),
        ReasoningStep(content=f"goal: {goal}", operation="goal"),
        ReasoningStep(content=f"use: {rule}", operation="use_theorem"),
    )
    return Problem(
        question_template=question,
        steps=header + steps,
        answer=answer,
        stage=stage,
        domain=Domain.GEOMETRY,
        problem_type=problem_type,
        difficulty=1.0,
        spin_slots={},
        numeric_answer=numeric_answer,
        symbolic_answer=answer,
    )


def _pair(x: int | Fraction, y: int | Fraction) -> str:
    return f"({fmt_frac(x)},{fmt_frac(y)})"


def _matrix(a: int, b: int, c: int, d: int) -> str:
    return f"({fmt_int(a)},{fmt_int(b)};{fmt_int(c)},{fmt_int(d)})"


def _choice(rng: random.Random, values: tuple[str, ...]) -> str:
    return rng.choice(values)


@GeneratorRegistry.register("vector_matrix_geometry_bridge_11_19")
class VectorMatrixGeometryBridgeGenerator(ProblemGenerator):
    @property
    def stage(self) -> str:
        return "11.19"

    @property
    def domain(self) -> Domain:
        return Domain.GEOMETRY

    @property
    def problem_types(self) -> List[str]:
        return [
            "vector_displacement",
            "dot_perpendicular",
            "norm_compute",
            "projection_exact",
            "projection_zero_reject",
            "determinant_orientation",
            "matrix_transform",
            "rotation_matrix_quadrant",
            "inverse_matrix_gate",
            "parametric_line_point",
            "cauchy_schwarz_check",
            "cauchy_schwarz_equality",
        ]

    def generate_reasoning(self, problem_data):
        return ()

    def _border_coord(self, rng: random.Random) -> int:
        return rng.choice(BORDERS + [rng.randint(-24, 24) for _ in range(6)])

    def generate(self, problem_type: Optional[str] = None, difficulty: float = 1.0, **kwargs) -> Problem:
        rng = kwargs.get("_rng", random)
        problem_type = problem_type or rng.choice(self.problem_types)

        if problem_type == "vector_displacement":
            px, py = self._border_coord(rng), self._border_coord(rng)
            vx, vy = rng.choice([(0, 1), (1, 0), (-1, 1), (9, -10), (99, 1), (-3, -4)])
            qx, qy = px + vx, py + vy
            question = _choice(
                rng,
                (
                    f"Point $P={_pair(px, py)}$ moves by vector $v={_pair(vx, vy)}$. Find $Q=P+v$.",
                    f"Compute $P+v$ for $P={_pair(px, py)}$, $v={_pair(vx, vy)}$.",
                    f"For $P={_pair(px, py)}$ and $v={_pair(vx, vy)}$, determine $Q$.",
                    f"What point results from adding $v={_pair(vx, vy)}$ to $P={_pair(px, py)}$?",
                ),
            )
            steps = (
                _step(f"P={_pair(px, py)}", "point"),
                _step(f"v={_pair(vx, vy)}", "vector"),
                _step("Q=P+v", "translate"),
                _step(f"Q=({fmt_int(px)}+{fmt_int(vx)},{fmt_int(py)}+{fmt_int(vy)})", "substitute"),
                _step(f"Q={_pair(qx, qy)}", "result"),
            )
            return _problem(question=question, steps=steps, answer=_pair(qx, qy), stage=self.stage, problem_type=problem_type)

        if problem_type == "dot_perpendicular":
            ux, uy = rng.choice([(3, 4), (5, 12), (99, 1), (1, 0), (0, 1)])
            scale = rng.choice([1, 2, -1, 10])
            vx, vy = scale * uy, -scale * ux
            question = _choice(
                rng,
                (
                    f"Are vectors $u={_pair(ux, uy)}$ and $v={_pair(vx, vy)}$ perpendicular?",
                    f"Check whether ${_pair(ux, uy)}\\cdot{_pair(vx, vy)}=0$.",
                    f"Classify $u={_pair(ux, uy)}$, $v={_pair(vx, vy)}$ as orthogonal or not.",
                    f"Determine if $u={_pair(ux, uy)}$ is perpendicular to $v={_pair(vx, vy)}$.",
                ),
            )
            steps = (
                _step(f"u·v={fmt_int(ux)}({fmt_int(vx)})+{fmt_int(uy)}({fmt_int(vy)})", "dot"),
                _step(f"u·v={fmt_int(ux * vx)}+{fmt_int(uy * vy)}", "multiply"),
                _step("u·v=0", "sum"),
                _step("gate: u·v=0 = true", "gate"),
            )
            return _problem(question=question, steps=steps, answer="true", stage=self.stage, problem_type=problem_type, numeric_answer=1.0)

        if problem_type == "norm_compute":
            x, y = rng.choice([(3, 4), (5, 12), (8, 15), (0, 9), (9, 0), (20, 21)])
            norm2 = x * x + y * y
            norm = int(norm2**0.5)
            question = _choice(
                rng,
                (
                    f"Find the length of vector $v={_pair(x, y)}$.",
                    f"Compute $len({_pair(x, y)})$.",
                    f"What is the length of $v={_pair(x, y)}$?",
                    f"Evaluate the vector length for coordinates ${_pair(x, y)}$.",
                ),
            )
            steps = (
                _step("len(v)²=x²+y²", "norm_formula"),
                _step(f"len(v)²={fmt_int(x)}²+{fmt_int(y)}²", "substitute"),
                _step(f"len(v)²={fmt_int(x * x)}+{fmt_int(y * y)}", "square"),
                _step(f"len(v)²={fmt_int(norm2)}", "sum"),
                _step(f"len(v)={fmt_int(norm)}", "sqrt"),
            )
            return _problem(question=question, steps=steps, answer=fmt_int(norm), stage=self.stage, problem_type=problem_type, numeric_answer=float(norm))

        if problem_type == "projection_exact":
            vx, vy = rng.choice([(3, 1), (1, 2), (2, 0), (0, 5)])
            scale = rng.choice([2, -1, 3, 10])
            ux, uy = scale * vx, scale * vy
            vv = vx * vx + vy * vy
            uv = ux * vx + uy * vy
            coeff = Fraction(uv, vv)
            answer = _pair(coeff * vx, coeff * vy)
            question = _choice(
                rng,
                (
                    f"Find $p_v(u)$ for $u={_pair(ux, uy)}$, $v={_pair(vx, vy)}$.",
                    f"Compute $p_v(u)$ for $u={_pair(ux, uy)}$, $v={_pair(vx, vy)}$.",
                    f"Evaluate $p_v(u)$ with $u={_pair(ux, uy)}$, $v={_pair(vx, vy)}$.",
                    f"Evaluate $((u\\cdot v)/(v\\cdot v))v$ for $u={_pair(ux, uy)}$, $v={_pair(vx, vy)}$.",
                ),
            )
            steps = (
                _step(f"v·v={fmt_int(vx)}²+{fmt_int(vy)}²={fmt_int(vv)}", "dot"),
                _step("gate: v·v≠0 = true", "gate"),
                _step(f"u·v={fmt_int(ux)}({fmt_int(vx)})+{fmt_int(uy)}({fmt_int(vy)})={fmt_int(uv)}", "dot"),
                _step("p_v(u)=(u·v)/(v·v)v", "projection"),
                _step(f"p_v(u)={fmt_frac(coeff)}{_pair(vx, vy)}", "scale"),
                _step(f"p_v(u)={answer}", "result"),
            )
            return _problem(question=question, steps=steps, answer=answer, stage=self.stage, problem_type=problem_type)

        if problem_type == "projection_zero_reject":
            ux, uy = rng.choice([(6, 2), (0, 1), (99, -100)])
            question = _choice(
                rng,
                (
                    f"Can $p_v(u)$ use $v=(0,0)$?",
                    f"Evaluate $p_v(u)$ for $u={_pair(ux, uy)}$ and $v=(0,0)$.",
                    f"Check denominator for $v=(0,0)$.",
                    f"Determine whether $p_v(u)$ is defined for $v=(0,0)$.",
                ),
            )
            steps = (
                _step("v=(0,0)", "vector"),
                _step("v·v=0²+0²", "dot"),
                _step("v·v=0", "sum"),
                _step("gate: v·v≠0 = false", "gate"),
                _step("p_v(u)=undefined", "result"),
            )
            return _problem(question=question, steps=steps, answer="undefined", stage=self.stage, problem_type=problem_type)

        if problem_type == "determinant_orientation":
            a, b, c, d = rng.choice([(2, 1, 5, 3), (1, 2, 3, 4), (99, 1, 100, 2), (0, 1, -1, 0)])
            det = a * d - b * c
            orientation = "1" if det > 0 else "−1" if det < 0 else "0"
            question = _choice(
                rng,
                (
                    f"Find the signed area factor of $M={_matrix(a, b, c, d)}$.",
                    f"Compute $det(M)$ for $M={_matrix(a, b, c, d)}$.",
                    f"What is $sgn(det(M))$ for $M={_matrix(a, b, c, d)}$?",
                    f"Evaluate the determinant of the 2 by 2 transform ${_matrix(a, b, c, d)}$.",
                ),
            )
            steps = (
                _step("det(M)=ad-bc", "det_formula"),
                _step(f"det(M)={fmt_int(a)}({fmt_int(d)})-{fmt_int(b)}({fmt_int(c)})", "substitute"),
                _step(f"det(M)={fmt_int(a * d)}-{fmt_int(b * c)}", "multiply"),
                _step(f"det(M)={fmt_int(det)}", "subtract"),
                _step(f"sgn(det)={orientation}", "orientation"),
            )
            return _problem(question=question, steps=steps, answer=fmt_int(det), stage=self.stage, problem_type=problem_type, numeric_answer=float(det))

        if problem_type == "matrix_transform":
            x, y = rng.choice([(3, 4), (0, 9), (99, 1), (-2, 5)])
            a, b, c, d = rng.choice([(2, 0, 0, 3), (-1, 0, 0, 1), (1, 2, 0, 1), (1, 0, 3, 1)])
            wx, wy = a * x + b * y, c * x + d * y
            question = _choice(
                rng,
                (
                    f"Apply $M={_matrix(a, b, c, d)}$ to $v={_pair(x, y)}$.",
                    f"Find $Mv$ for $M={_matrix(a, b, c, d)}$, $v={_pair(x, y)}$.",
                    f"Compute the image of vector ${_pair(x, y)}$ under ${_matrix(a, b, c, d)}$.",
                    f"Evaluate the 2 by 2 transform $M{_pair(x, y)}$ where $M={_matrix(a, b, c, d)}$.",
                ),
            )
            steps = (
                _step("Mv=(ax+by,cx+dy)", "matrix_vector"),
                _step(f"Mv=({fmt_int(a)}({fmt_int(x)})+{fmt_int(b)}({fmt_int(y)}),{fmt_int(c)}({fmt_int(x)})+{fmt_int(d)}({fmt_int(y)}))", "substitute"),
                _step(f"Mv=({fmt_int(a * x)}+{fmt_int(b * y)},{fmt_int(c * x)}+{fmt_int(d * y)})", "multiply"),
                _step(f"Mv={_pair(wx, wy)}", "result"),
            )
            return _problem(question=question, steps=steps, answer=_pair(wx, wy), stage=self.stage, problem_type=problem_type)

        if problem_type == "rotation_matrix_quadrant":
            x, y = rng.choice([(3, 4), (1, 9), (99, 1), (0, 10)])
            wx, wy = -y, x
            question = _choice(
                rng,
                (
                    f"Rotate point ${_pair(x, y)}$ by $π/2$ about the origin.",
                    f"Use the $π/2$ rotation matrix on vector ${_pair(x, y)}$.",
                    f"Find the image of ${_pair(x, y)}$ under $π/2$ rotation.",
                    f"Compute $R_{{π/2}}{_pair(x, y)}$.",
                ),
            )
            steps = (
                _step("R=(0,-1;1,0)", "matrix"),
                _step("R(x,y)=(-y,x)", "rotation"),
                _step(f"R{_pair(x, y)}=(0·{fmt_int(x)}−1·{fmt_int(y)},1·{fmt_int(x)}+0·{fmt_int(y)})", "substitute"),
                _step(f"R{_pair(x, y)}={_pair(wx, wy)}", "result"),
            )
            return _problem(question=question, steps=steps, answer=_pair(wx, wy), stage=self.stage, problem_type=problem_type)

        if problem_type == "inverse_matrix_gate":
            a, b, c, d = rng.choice([(2, 1, 4, 2), (1, 2, 3, 6), (0, 0, 1, 9), (99, 100, 99, 100)])
            det = a * d - b * c
            question = _choice(
                rng,
                (
                    f"Is $M={_matrix(a, b, c, d)}$ invertible?",
                    f"Check the inverse gate for $M={_matrix(a, b, c, d)}$.",
                    f"Determine whether matrix ${_matrix(a, b, c, d)}$ has an inverse.",
                    f"Use determinant nonzero test on $M={_matrix(a, b, c, d)}$.",
                ),
            )
            steps = (
                _step("gate: det(M)≠0", "gate"),
                _step(f"det(M)={fmt_int(a)}({fmt_int(d)})-{fmt_int(b)}({fmt_int(c)})", "substitute"),
                _step(f"det(M)={fmt_int(det)}", "result"),
                _step("gate: det(M)≠0 = false", "gate"),
                _step("M^{-1}=undefined", "result"),
            )
            return _problem(question=question, steps=steps, answer="false", stage=self.stage, problem_type=problem_type, numeric_answer=0.0)

        if problem_type == "parametric_line_point":
            px, py = rng.choice([(0, 0), (1, -1), (99, 100)])
            vx, vy = rng.choice([(2, 3), (1, 0), (0, -5)])
            t = rng.choice([-1, 0, 1, 10])
            qx, qy = px + t * vx, py + t * vy
            question = _choice(
                rng,
                (
                    f"On line $L(t)=P+tv$, with $P={_pair(px, py)}$, $v={_pair(vx, vy)}$, find $L({fmt_int(t)})$.",
                    f"Evaluate line $P+t v$ for $P={_pair(px, py)}$, $v={_pair(vx, vy)}$, $t={fmt_int(t)}$.",
                    f"Find the point on $L=P+tv$ for $P={_pair(px, py)}$, $v={_pair(vx, vy)}$, $t={fmt_int(t)}$.",
                    f"Compute $P+tv$ using $P={_pair(px, py)}$, $v={_pair(vx, vy)}$, $t={fmt_int(t)}$.",
                ),
            )
            steps = (
                _step("L(t)=P+tv", "line"),
                _step(f"L({fmt_int(t)})={_pair(px, py)}+{fmt_int(t)}{_pair(vx, vy)}", "substitute"),
                _step(f"L({fmt_int(t)})=({fmt_int(px)}+{fmt_int(t * vx)},{fmt_int(py)}+{fmt_int(t * vy)})", "scale"),
                _step(f"L({fmt_int(t)})={_pair(qx, qy)}", "result"),
            )
            return _problem(question=question, steps=steps, answer=_pair(qx, qy), stage=self.stage, problem_type=problem_type)

        if problem_type == "cauchy_schwarz_check":
            ux, uy, vx, vy = rng.choice([(3, 4, 8, -6), (1, 2, 2, 1), (99, 1, 1, 99)])
            dot = ux * vx + uy * vy
            uu = ux * ux + uy * uy
            vv = vx * vx + vy * vy
            lhs = dot * dot
            rhs = uu * vv
            question = _choice(
                rng,
                (
                    f"Check Cauchy-Schwarz for $u={_pair(ux, uy)}$, $v={_pair(vx, vy)}$.",
                    f"Verify $(u\\cdot v)^2\\leq(u\\cdot u)(v\\cdot v)$ for $u={_pair(ux, uy)}$, $v={_pair(vx, vy)}$.",
                    f"Compare the dot-square bound for vectors ${_pair(ux, uy)}$ and ${_pair(vx, vy)}$.",
                    f"Determine if the Cauchy bound holds for $u={_pair(ux, uy)}$, $v={_pair(vx, vy)}$.",
                ),
            )
            steps = (
                _step(f"u·v={fmt_int(dot)}", "dot"),
                _step(f"u·u={fmt_int(uu)}", "dot"),
                _step(f"v·v={fmt_int(vv)}", "dot"),
                _step(f"(u·v)²={fmt_int(lhs)}", "square"),
                _step(f"(u·u)(v·v)={fmt_int(uu)}({fmt_int(vv)})={fmt_int(rhs)}", "multiply"),
                _step(f"gate: {fmt_int(lhs)}≤{fmt_int(rhs)} = true", "gate"),
            )
            return _problem(question=question, steps=steps, answer="true", stage=self.stage, problem_type=problem_type, numeric_answer=1.0)

        if problem_type == "cauchy_schwarz_equality":
            vx, vy = rng.choice([(3, 4), (1, 0), (0, 9), (99, 100)])
            k = rng.choice([0, 1, -1, 10])
            ux, uy = k * vx, k * vy
            question = _choice(
                rng,
                (
                    f"Check equality in Cauchy-Schwarz for $u={_pair(ux, uy)}$, $v={_pair(vx, vy)}$.",
                    f"Check if $u=kv$ for $u={_pair(ux, uy)}$, $v={_pair(vx, vy)}$.",
                    f"Classify the equality case for vectors ${_pair(ux, uy)}$ and ${_pair(vx, vy)}$.",
                    f"Determine the Cauchy-Schwarz equality gate for $u={_pair(ux, uy)}$, $v={_pair(vx, vy)}$.",
                ),
            )
            steps = (
                _step(f"u={_pair(ux, uy)}", "vector"),
                _step(f"v={_pair(vx, vy)}", "vector"),
                _step(f"u={fmt_int(k)}v", "scalar_multiple"),
                _step("gate: u=kv = true", "gate"),
                _step("CS_eq=true", "result"),
            )
            return _problem(question=question, steps=steps, answer="true", stage=self.stage, problem_type=problem_type, numeric_answer=1.0)

        raise ValueError(f"unknown problem_type for {self.stage}: {problem_type}")
