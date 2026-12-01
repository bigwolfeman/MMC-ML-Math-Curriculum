"""Stage 64.7-64.11 and 64.13 curved and non-Euclidean geometry bridge."""

from __future__ import annotations

import random
from fractions import Fraction
from typing import List, Optional, Sequence

from olympiad_data.core.types import Domain
from olympiad_data.generators.base import Problem, ProblemGenerator, ReasoningStep
from olympiad_data.generators.registry import GeneratorRegistry
from olympiad_data.generators.trace_notation import MINUS, num, paren, signed

__all__ = [
    "SphericalRadianGeometryGenerator",
    "HyperbolicDiskHalfPlaneGenerator",
    "LorentzKleinModelGenerator",
    "HyperbolicModelConversionGenerator",
    "SphereConeCalculusGeometryGenerator",
    "CurvedGeometryAssemblyGenerator",
]


def _step(content: str, operation: str = "calc") -> ReasoningStep:
    return ReasoningStep(content=f"${content}$", operation=operation)


def _choice(rng: random.Random, values: Sequence):
    return values[rng.randrange(len(values))]


def _fmt_int(value: int) -> str:
    """One minus glyph, delegated to the shared notation primitive."""
    return num(value)


def _fmt_frac(value: Fraction | int) -> str:
    """One minus glyph for rationals; integers render without a denominator."""
    return num(Fraction(value))


def _par(value: Fraction | int) -> str:
    """Parenthesise a negative operand so `a·−b` never appears."""
    return paren(Fraction(value))


def _base(value: Fraction | int) -> str:
    """Parenthesise before an exponent: bare `3/5²` reads as `3/25`."""
    value = Fraction(value)
    rendered = num(value)
    return f"({rendered})" if value.denominator != 1 or value < 0 else rendered


def _imag(value: Fraction | int) -> str:
    """Imaginary part as a coefficient of i: `2i`, `(1/2)i`, `i`."""
    value = Fraction(value)
    if value == 1:
        return "i"
    return f"({num(value)})i" if value.denominator != 1 else f"{num(value)}i"


def _fmt_pi(value: Fraction | int) -> str:
    value = Fraction(value)
    if value == 0:
        return "0"
    sign = MINUS if value < 0 else ""
    magnitude = abs(value)
    if magnitude == 1:
        return f"{sign}π"
    if magnitude.denominator == 1:
        return f"{sign}{magnitude.numerator}π"
    if magnitude.numerator == 1:
        return f"{sign}π/{magnitude.denominator}"
    return f"{sign}{magnitude.numerator}π/{magnitude.denominator}"


def _pair(x: int | Fraction, y: int | Fraction) -> str:
    return f"({_fmt_frac(x)},{_fmt_frac(y)})"


def _triple(x: int | Fraction, y: int | Fraction, z: int | Fraction) -> str:
    return f"({_fmt_frac(x)},{_fmt_frac(y)},{_fmt_frac(z)})"


# ---------------------------------------------------------------------------
# Shared parametric families
#
# Every widened stage in this file draws from these three banks rather than
# from a per-branch list of hardcoded instances. Each bank exists because it
# makes an EXACT identity available, so the derivation stays in Q and no line
# has to round:
#
#   _TRIPLES      a²+b²=c², so (a/c,b/c) is an exact rational unit vector --
#                 the only way to put a point exactly on a sphere, on the
#                 light cone, or exactly on the Poincare/Klein boundary.
#   _RAPIDITY_K   for integer k the disk point r=(k−1)/(k+1) satisfies
#                 (1+r)/(1−r)=k exactly, so every hyperbolic distance in this
#                 file closes to ln(k) with no transcendental arithmetic. The
#                 same k gives the exact hyperboloid point ((k²+1)/2k,
#                 (k²−1)/2k, 0) and the exact orthogonal-circle pair
#                 c=(k²+1)/2k, rho=(k²−1)/2k with c²−rho²=1.
#   _PI_ANGLES    fractions of pi strictly inside (0,pi), so spherical excess
#                 and hyperbolic defect are exact pi-multiples.
#
# 64.13 deliberately keeps its own narrower copies of the first two: its
# regression test pins ln(2)..ln(8), and that stage is already fixed.
# ---------------------------------------------------------------------------
_TRIPLES = ((3, 4, 5), (5, 12, 13), (8, 15, 17), (7, 24, 25), (20, 21, 29), (9, 40, 41))
_RAPIDITY_K = (2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12)
_PI_ANGLES = (
    Fraction(1, 6), Fraction(1, 4), Fraction(1, 3), Fraction(5, 12),
    Fraction(1, 2), Fraction(7, 12), Fraction(2, 3), Fraction(3, 4), Fraction(5, 6),
)
# Rational unit directions (a,b,c) with a²+b²=c², including the two axis
# directions. Used to place a point at an exact rational distance t from the
# origin: (a·t/c, b·t/c) has norm exactly t.
_UNIT_DIRECTIONS = ((1, 0, 1), (0, 1, 1), (3, 4, 5), (4, 3, 5), (5, 12, 13), (12, 5, 13))
# Exact rational radii strictly inside the unit disk.
_INNER_RADII = (
    Fraction(1, 2), Fraction(1, 3), Fraction(2, 3), Fraction(1, 4), Fraction(3, 4),
    Fraction(1, 5), Fraction(2, 5), Fraction(3, 5), Fraction(4, 5), Fraction(1, 6), Fraction(5, 6),
)
# Radii on or outside the boundary, for the rejection half of every gate.
_OUTER_RADII = (Fraction(1), Fraction(5, 4), Fraction(4, 3), Fraction(3, 2), Fraction(7, 5))


def _signed_direction(rng: random.Random) -> tuple[int, int, int]:
    """A rational unit direction with independently drawn coordinate signs."""
    a, b, c = _choice(rng, _UNIT_DIRECTIONS)
    if a and rng.random() < 0.5:
        a = -a
    if b and rng.random() < 0.5:
        b = -b
    return a, b, c


def _disk_point(rng: random.Random, radii: Sequence[Fraction]) -> tuple[Fraction, Fraction, Fraction]:
    """Point at exact rational norm t from the origin, plus that norm."""
    a, b, c = _signed_direction(rng)
    t = _choice(rng, radii)
    return Fraction(a, c) * t, Fraction(b, c) * t, t


def _pi_reduction(numerator: int, denominator: int) -> str:
    """`20π/6=10π/3`, or just `4π` when the form is already in lowest terms.

    Emitting the unreduced form first keeps the multiplication and the
    reduction on separate sides of an equals sign instead of asking the reader
    to do both at once.
    """
    raw = f"{numerator}π" if denominator == 1 else f"{numerator}π/{denominator}"
    reduced = _fmt_pi(Fraction(numerator, denominator))
    return reduced if raw == reduced else f"{raw}={reduced}"


def _linear_terms(coeffs: Sequence[int], names: Sequence[str]) -> str:
    """`3x+4y`, `x+2y−2z`, `−5y` -- zero coefficients dropped, one minus glyph."""
    parts: List[str] = []
    for coeff, name in zip(coeffs, names):
        if coeff == 0:
            continue
        magnitude = abs(coeff)
        body = name if magnitude == 1 else f"{magnitude}{name}"
        if not parts:
            parts.append(f"{MINUS}{body}" if coeff < 0 else body)
        else:
            parts.append(f"{'+' if coeff > 0 else MINUS}{body}")
    return "".join(parts)


def _problem(
    *,
    question: str,
    steps: tuple[ReasoningStep, ...],
    answer: str,
    stage: str,
    problem_type: str,
) -> Problem:
    return Problem(
        question_template=question,
        steps=steps,
        answer=answer,
        stage=stage,
        domain=Domain.GEOMETRY,
        problem_type=problem_type,
        difficulty=1.0,
        spin_slots={},
        numeric_answer=None,
        symbolic_answer=answer,
    )


class _CurvedGeometryBase(ProblemGenerator):
    @property
    def domain(self) -> Domain:
        return Domain.GEOMETRY

    def generate_reasoning(self, problem_data):
        return ()


@GeneratorRegistry.register("spherical_radian_geometry_64_7")
class SphericalRadianGeometryGenerator(_CurvedGeometryBase):
    @property
    def stage(self) -> str:
        return "64.7"

    # Degree angles that convert to an exact pi-fraction (every multiple of 15
    # does) and are strictly between 0 and 180.
    _DEGREES = (15, 30, 45, 60, 75, 90, 105, 120, 135, 150, 165)

    @property
    def problem_types(self) -> List[str]:
        return ["excess_from_degrees", "arc_length_radian", "area_from_excess", "antipodal_not_unique"]

    def generate(self, problem_type: Optional[str] = None, difficulty: float = 1.0, **kwargs) -> Problem:
        rng = kwargs.get("_rng", random)
        # The uniqueness gate is the only branch whose answer is a verdict; the
        # three numeric branches carry 3x its weight so no single answer string
        # dominates the stage.
        problem_type = problem_type or rng.choices(self.problem_types, weights=(3, 3, 3, 2), k=1)[0]

        if problem_type == "excess_from_degrees":
            # A spherical triangle needs angle sum > pi, i.e. > 180 degrees.
            while True:
                deg_a, deg_b, deg_c = (_choice(rng, self._DEGREES) for _ in range(3))
                if deg_a + deg_b + deg_c > 180:
                    break
            rad_a, rad_b, rad_c = (Fraction(d, 180) for d in (deg_a, deg_b, deg_c))
            total = rad_a + rad_b + rad_c
            excess = total - 1
            answer = _fmt_pi(excess)
            question = _choice(
                rng,
                (
                    f"On $S$, angles are ${deg_a}°,{deg_b}°,{deg_c}°$. Find $E$ in rad.",
                    f"Find $E$ for angles ${deg_a}°,{deg_b}°,{deg_c}°$ on $R=1$.",
                    f"Convert ${deg_a}°,{deg_b}°,{deg_c}°$ and compute $E$.",
                ),
            )
            steps = (
                _step(f"A={deg_a}π/180={_fmt_pi(rad_a)}", "convert"),
                _step(f"B={deg_b}π/180={_fmt_pi(rad_b)}", "convert"),
                _step(f"C={deg_c}π/180={_fmt_pi(rad_c)}", "convert"),
                _step(f"sum={_fmt_pi(rad_a)}+{_fmt_pi(rad_b)}+{_fmt_pi(rad_c)}={_fmt_pi(total)}", "sum"),
                _step("E=sum−π", "formula"),
                _step(f"E={_fmt_pi(total)}−π={answer}", "result"),
            )
            return _problem(question=question, steps=steps, answer=answer, stage=self.stage, problem_type=problem_type)

        if problem_type == "arc_length_radian":
            radius = rng.randint(1, 12)
            theta = _choice(rng, _PI_ANGLES)
            answer = _fmt_pi(Fraction(radius) * theta)
            question = _choice(
                rng,
                (
                    f"On $S$ radius ${radius}$, find arc length for angle ${_fmt_pi(theta)}$.",
                    f"$R={radius}$, $θ={_fmt_pi(theta)}$. Compute arc length.",
                    f"Find $s=Rθ$ for $R={radius}$, $θ={_fmt_pi(theta)}$.",
                ),
            )
            steps = (
                _step(f"R={_fmt_int(radius)},θ={_fmt_pi(theta)}", "given"),
                _step("s=Rθ", "formula"),
                _step(f"s={_fmt_int(radius)}·{_fmt_pi(theta)}", "substitute"),
                # The multiplication stays on the line that produces the value:
                # a bare `s=27π/4` would introduce 27 with nothing to derive it.
                _step(
                    f"s=({_fmt_int(radius)}·{theta.numerator})π"
                    f"{'' if theta.denominator == 1 else f'/{theta.denominator}'}"
                    f"={_pi_reduction(radius * theta.numerator, theta.denominator)}",
                    "result",
                ),
            )
            return _problem(question=question, steps=steps, answer=answer, stage=self.stage, problem_type=problem_type)

        if problem_type == "area_from_excess":
            radius = rng.randint(1, 9)
            excess = _choice(rng, _PI_ANGLES)
            answer = _fmt_pi(Fraction(radius * radius) * excess)
            question = _choice(
                rng,
                (
                    f"On $S$ radius ${radius}$, find area for $E={_fmt_pi(excess)}$.",
                    f"$R={radius}$, $E={_fmt_pi(excess)}$. Compute triangle area.",
                    f"Use $area=R²E$ with $R={radius}$, $E={_fmt_pi(excess)}$.",
                ),
            )
            steps = (
                _step(f"R={_fmt_int(radius)},E={_fmt_pi(excess)}", "given"),
                _step("area=R²E", "formula"),
                _step(f"R²={_fmt_int(radius)}²={_fmt_int(radius * radius)}", "square"),
                _step(
                    f"area={_fmt_int(radius * radius)}·{_fmt_pi(excess)}"
                    f"={_pi_reduction(radius * radius * excess.numerator, excess.denominator)}",
                    "result",
                ),
            )
            return _problem(question=question, steps=steps, answer=answer, stage=self.stage, problem_type=problem_type)

        if problem_type == "antipodal_not_unique":
            # Both verdicts are reachable and both are DECIDED by an exact
            # rational dot product: P·Q=−1 iff Q is the antipode of P, which is
            # exactly when the shortest arc stops being unique. Previously this
            # branch asserted "unique=false" for a point it never named.
            a, b, c = _signed_direction(rng)
            px, py = Fraction(a, c), Fraction(b, c)
            antipodal = rng.random() < 0.5
            if antipodal:
                qx, qy = -px, -py
            else:
                # Rotate a quarter turn: still a unit vector, dot product 0.
                qx, qy = -py, px
            dot_x, dot_y = px * qx, py * qy
            dot = dot_x + dot_y
            unique = dot != -1
            answer = "true" if unique else "false"
            p_vec, q_vec = _triple(px, py, 0), _triple(qx, qy, 0)
            question = _choice(
                rng,
                (
                    f"Check unique shortest arc on $S$ for $P={p_vec}$, $Q={q_vec}$.",
                    f"Check uniqueness for $P={p_vec}$ and $Q={q_vec}$.",
                    f"For $P={p_vec}$, $Q={q_vec}$, is the shortest path unique?",
                ),
            )
            steps = (
                _step(f"P={p_vec},Q={q_vec}", "given"),
                _step(f"P·Q={_par(px)}·{_par(qx)}+{_par(py)}·{_par(qy)}", "substitute"),
                _step(f"P·Q={_fmt_frac(dot_x)}{signed(dot_y)}={_fmt_frac(dot)}", "result"),
                _step(f"gate: P·Q={MINUS}1 = {str(not unique).lower()}", "gate"),
                _step(f"n_geo={'1' if unique else '∞'}", "count"),
                _step(f"unique={answer}", "result"),
            )
            return _problem(question=question, steps=steps, answer=answer, stage=self.stage, problem_type=problem_type)

        raise ValueError(f"unsupported problem_type: {problem_type}")


@GeneratorRegistry.register("hyperbolic_disk_half_plane_64_8")
class HyperbolicDiskHalfPlaneGenerator(_CurvedGeometryBase):
    @property
    def stage(self) -> str:
        return "64.8"

    @property
    def problem_types(self) -> List[str]:
        return [
            "disk_boundary_reject",
            "disk_radial_distance",
            "disk_diameter_distance",
            "orthogonal_circle_geodesic",
            "upper_half_plane_distance",
            "upper_half_plane_boundary",
            "hyperbolic_defect",
            "area_from_defect",
        ]

    def generate(self, problem_type: Optional[str] = None, difficulty: float = 1.0, **kwargs) -> Problem:
        rng = kwargs.get("_rng", random)
        problem_type = problem_type or rng.choice(self.problem_types)

        if problem_type == "disk_boundary_reject":
            # Both verdicts reachable: (a/c,b/c)·t has norm exactly t, so t<1
            # is inside D and t>=1 is on or outside the boundary.
            inside = rng.random() < 0.5
            px, py, t = _disk_point(rng, _INNER_RADII if inside else _OUTER_RADII)
            x2, y2 = px * px, py * py
            r2 = x2 + y2
            answer = "true" if r2 < 1 else "false"
            point = _pair(px, py)
            question = _choice(
                rng,
                (
                    f"Check $P∈D$ for $P={point}$.",
                    f"Check $D$ membership for $P={point}$.",
                    f"Evaluate $x²+y²<1$ for $P={point}$.",
                ),
            )
            steps = (
                _step(f"P={point}", "given"),
                _step(f"r²={_base(px)}²+{_base(py)}²", "square"),
                _step(f"r²={_fmt_frac(x2)}+{_fmt_frac(y2)}", "sum"),
                _step(f"r²={_fmt_frac(r2)}", "result"),
                _step(f"gate: r²<1 = {answer}", "gate"),
                _step(f"P∈D={answer}", "result"),
            )
            return _problem(question=question, steps=steps, answer=answer, stage=self.stage, problem_type=problem_type)

        if problem_type == "disk_radial_distance":
            # r=(k−1)/(k+1) makes (1+r)/(1−r)=k EXACTLY, so d=ln(k) closes in Q
            # for every integer k -- the same rapidity identity 64.13 uses.
            k = _choice(rng, _RAPIDITY_K)
            radius = Fraction(k - 1, k + 1)
            one_plus = Fraction(1) + radius
            one_minus = Fraction(1) - radius
            answer = f"ln({k})"
            question = _choice(
                rng,
                (
                    f"In $D$, find $d(0,{_fmt_frac(radius)})$.",
                    f"Compute $D$ distance from $0$ to ${_fmt_frac(radius)}$.",
                    f"Use $D$ formula for $r={_fmt_frac(radius)}$.",
                ),
            )
            steps = (
                _step(f"r={_fmt_frac(radius)}", "given"),
                _step("d=ln((1+r)/(1−r))", "formula"),
                _step(f"1+r={_fmt_frac(one_plus)},1−r={_fmt_frac(one_minus)}", "substitute"),
                _step(f"d=ln({_fmt_frac(one_plus)}·{_fmt_frac(1 / one_minus)})", "reciprocal"),
                _step(f"d={answer}", "result"),
            )
            return _problem(question=question, steps=steps, answer=answer, stage=self.stage, problem_type=problem_type)

        if problem_type == "disk_diameter_distance":
            # u=−r, v=r with r=(k−1)/(k+1): t=2r/(1+r²) and (1+t)/(1−t)=k²
            # exactly, so d=ln(k²).
            k = _choice(rng, _RAPIDITY_K)
            radius = Fraction(k - 1, k + 1)
            gap = 2 * radius
            denom = 1 + radius * radius
            t = gap / denom
            one_plus = 1 + t
            one_minus = 1 - t
            square = k * k
            answer = f"ln({square})"
            question = _choice(
                rng,
                (
                    f"In $D$, find distance from ${_fmt_frac(-radius)}$ to ${_fmt_frac(radius)}$.",
                    f"Compute diameter distance between $u={_fmt_frac(-radius)}$ and $v={_fmt_frac(radius)}$.",
                    f"Find $D$ distance for points ${_fmt_frac(-radius)},{_fmt_frac(radius)}$.",
                ),
            )
            steps = (
                _step(f"u={_fmt_frac(-radius)},v={_fmt_frac(radius)}", "given"),
                _step("t=|u−v|/|1−uv|", "formula"),
                _step(f"|u−v|={_fmt_frac(gap)},|1−uv|=1+{_fmt_frac(radius * radius)}={_fmt_frac(denom)}", "substitute"),
                _step(f"t={_fmt_frac(gap)}·{_fmt_frac(1 / denom)}={_fmt_frac(t)}", "result"),
                _step("d=ln((1+t)/(1−t))", "formula"),
                _step(f"1+t={_fmt_frac(one_plus)},1−t={_fmt_frac(one_minus)}", "substitute"),
                _step(f"d=ln({_fmt_frac(one_plus)}·{_fmt_frac(1 / one_minus)})", "reciprocal"),
                _step(f"d={answer}", "result"),
            )
            return _problem(question=question, steps=steps, answer=answer, stage=self.stage, problem_type=problem_type)

        if problem_type == "orthogonal_circle_geodesic":
            # c=(k²+1)/2k, rho=(k²−1)/2k satisfies c²−rho²=1 identically, which
            # is exactly the orthogonal-to-boundary condition. Perturbing rho
            # breaks it, so both verdicts are reachable at any k.
            k = _choice(rng, _RAPIDITY_K)
            center = Fraction(k * k + 1, 2 * k)
            orthogonal = rng.random() < 0.5
            rho = Fraction(k * k - 1, 2 * k)
            if not orthogonal:
                rho = rho + _choice(rng, (Fraction(1, 2), Fraction(1), Fraction(1, 4)))
            c2 = center * center
            rho2_plus = rho * rho + 1
            geo = c2 == rho2_plus
            answer = "true" if geo else "false"
            question = _choice(
                rng,
                (
                    f"In $D$, check circle center $({_fmt_frac(center)},0)$ radius ${_fmt_frac(rho)}$.",
                    f"Check orthogonal-boundary gate for center ${_fmt_frac(center)}$, radius ${_fmt_frac(rho)}$.",
                    f"Is circle $c={_fmt_frac(center)}$, $rho={_fmt_frac(rho)}$ a $D$ geo?",
                ),
            )
            steps = (
                _step(f"c={_fmt_frac(center)},rho={_fmt_frac(rho)}", "given"),
                _step(f"c²={_fmt_frac(c2)}", "square"),
                _step(f"rho²+1={_fmt_frac(rho * rho)}+1", "square"),
                _step(f"rho²+1={_fmt_frac(rho2_plus)}", "sum"),
                _step(f"gate: c²=rho²+1 = {answer}", "gate"),
                _step(f"geo={answer}", "result"),
            )
            return _problem(question=question, steps=steps, answer=answer, stage=self.stage, problem_type=problem_type)

        if problem_type == "upper_half_plane_distance":
            # Two points on the imaginary axis with integer ratio m: the
            # H-distance is |ln(y2/y1)|=ln(m) whichever way round they are
            # drawn, which is what the absolute value is there to teach.
            m = _choice(rng, _RAPIDITY_K)
            base = rng.randint(1, 6)
            y1, y2 = (base, base * m) if rng.random() < 0.5 else (base * m, base)
            ratio = Fraction(y2, y1)
            answer = f"ln({m})"
            z1 = "i" if y1 == 1 else f"{y1}i"
            z2 = "i" if y2 == 1 else f"{y2}i"
            question = _choice(
                rng,
                (
                    f"In $H$, find distance from ${z1}$ to ${z2}$.",
                    f"Compute vertical $H$ distance between ${z1}$ and ${z2}$.",
                    f"Use $H$ formula for $z1={z1}$, $z2={z2}$.",
                ),
            )
            steps = (
                _step(f"z1={z1},z2={z2}", "given"),
                _step(f"y1={y1},y2={y2}", "coords"),
                _step("gate: y1>0,y2>0 = true", "gate"),
                _step("d=|ln(y2/y1)|", "formula"),
                _step(f"y2/y1={y2}/{y1}={_fmt_frac(ratio)}", "substitute"),
                _step(f"d=|ln({_fmt_frac(ratio)})|={answer}", "result"),
            )
            return _problem(question=question, steps=steps, answer=answer, stage=self.stage, problem_type=problem_type)

        if problem_type == "upper_half_plane_boundary":
            # y>0, y=0 and y<0 are all reachable; the gate now decides rather
            # than restating a fixed y=0 instance.
            x_part = rng.randint(-5, 5)
            y_part = _choice(
                rng,
                (Fraction(0), Fraction(0), Fraction(1, 2), Fraction(3), Fraction(-1, 2), Fraction(-4), Fraction(5, 3)),
            )
            inside = y_part > 0
            answer = "true" if inside else "false"
            z_text = f"{_fmt_int(x_part)}{'+' if y_part >= 0 else MINUS}{_imag(abs(y_part))}"
            question = _choice(
                rng,
                (
                    f"Is $z={z_text}$ inside the upper half-plane?",
                    f"Check half-plane membership for $z={z_text}$.",
                    f"Evaluate gate $y>0$ for $z={z_text}$.",
                ),
            )
            steps = (
                _step(f"z={z_text}", "given"),
                _step(f"y={_fmt_frac(y_part)}", "coord"),
                _step(f"gate: y>0 = {answer}", "gate"),
                _step(f"z∈H={answer}", "result"),
            )
            return _problem(question=question, steps=steps, answer=answer, stage=self.stage, problem_type=problem_type)

        if problem_type == "hyperbolic_defect":
            # A hyperbolic triangle needs angle sum < pi.
            while True:
                angle_a, angle_b, angle_c = (_choice(rng, _PI_ANGLES) for _ in range(3))
                total = angle_a + angle_b + angle_c
                if total < 1:
                    break
            defect = 1 - total
            answer = _fmt_pi(defect)
            angles = f"{_fmt_pi(angle_a)},{_fmt_pi(angle_b)},{_fmt_pi(angle_c)}"
            question = _choice(
                rng,
                (
                    f"An $H$ triangle has angles ${angles}$. Find $δ$.",
                    f"Compute $δ=π−sum$ for angles ${angles}$.",
                    f"Find angle $δ$ for ${angles}$.",
                ),
            )
            steps = (
                _step(f"A={_fmt_pi(angle_a)},B={_fmt_pi(angle_b)},C={_fmt_pi(angle_c)}", "given"),
                _step(f"sum={_fmt_pi(angle_a)}+{_fmt_pi(angle_b)}+{_fmt_pi(angle_c)}={_fmt_pi(total)}", "sum"),
                _step("δ=π−sum", "formula"),
                _step(f"δ=π−{_fmt_pi(total)}={answer}", "result"),
            )
            return _problem(question=question, steps=steps, answer=answer, stage=self.stage, problem_type=problem_type)

        if problem_type == "area_from_defect":
            curvature = -rng.randint(1, 5)
            defect = _choice(rng, _PI_ANGLES)
            area = defect / abs(curvature)
            answer = _fmt_pi(area)
            question = _choice(
                rng,
                (
                    f"For $K={_fmt_int(curvature)}$, find triangle area when $δ={_fmt_pi(defect)}$.",
                    f"$K={_fmt_int(curvature)}$, $δ={_fmt_pi(defect)}$. Compute area.",
                    f"Use $area=δ/|K|$ with $δ={_fmt_pi(defect)}$, $K={_fmt_int(curvature)}$.",
                ),
            )
            steps = (
                _step(f"K={_fmt_int(curvature)},δ={_fmt_pi(defect)}", "given"),
                _step("area=δ/|K|", "formula"),
                _step(f"|K|={abs(curvature)}", "abs"),
                _step(
                    f"area=({_fmt_pi(defect)})/{abs(curvature)}="
                    f"{'π' if defect.numerator == 1 else f'{defect.numerator}π'}"
                    f"/({defect.denominator}·{abs(curvature)})={answer}",
                    "result",
                ),
            )
            return _problem(question=question, steps=steps, answer=answer, stage=self.stage, problem_type=problem_type)

        raise ValueError(f"unsupported problem_type: {problem_type}")


@GeneratorRegistry.register("lorentz_klein_model_64_9")
class LorentzKleinModelGenerator(_CurvedGeometryBase):
    @property
    def stage(self) -> str:
        return "64.9"

    # Both banks are the module-level shared families -- see their definition
    # for why each identity is exact. Aliased here because the branches below
    # read them off self.
    _TRIPLES: Sequence[tuple[int, int, int]] = _TRIPLES
    _K_VALUES: Sequence[int] = _RAPIDITY_K

    @property
    def problem_types(self) -> List[str]:
        return [
            "hyperboloid_membership",
            "hyperboloid_distance",
            "light_cone",
            "klein_chord",
            "klein_boundary",
            "klein_center_distance",
        ]

    def generate(self, problem_type: Optional[str] = None, difficulty: float = 1.0, **kwargs) -> Problem:
        rng = kwargs.get("_rng", random)
        # The two numeric branches (ln(k) on the hyperboloid, ln(k)/2 in the
        # Klein model) are genuinely wide families; weighting them 3x against
        # the 4 boolean-verdict branches keeps the single most frequent ANSWER
        # string under the trivial-solver threshold.
        problem_type = problem_type or rng.choices(
            self.problem_types, weights=(1, 3, 1, 1, 1, 3), k=1
        )[0]

        if problem_type == "hyperboloid_membership":
            # Each branch was a single hardcoded instance (always answer
            # "true"). Now X0=(k^2+1)/2k, X1=(k^2-1)/2k, X2=0 lands EXACTLY
            # on the hyperboloid (B(X,X)=1) for any integer k -- a genuine
            # rapidity parametrization, not a coincidence -- and the
            # not-on-hyperboloid case perturbs X1 so B(X,X)!=1.
            want_on = rng.random() >= 0.5
            k = _choice(rng, self._K_VALUES)
            x0 = Fraction(k * k + 1, 2 * k)
            x1 = Fraction(k * k - 1, 2 * k)
            x2 = Fraction(0)
            if not want_on:
                x1 = x1 + 1
            b_val = x0 * x0 - x1 * x1 - x2 * x2
            on = b_val == 1 and x0 > 0
            answer = "true" if on else "false"
            point = _triple(x0, x1, x2)
            question = _choice(
                rng,
                (
                    f"Check $X∈L$ for $X={point}$.",
                    f"Evaluate Lorentz membership for $X={point}$.",
                    f"Check $B(X,X)=1$ for $X={point}$.",
                ),
            )
            steps = (
                _step(f"X={point}", "given"),
                _step("B(X,X)=X0²−X1²−X2²", "formula"),
                _step(f"B(X,X)={_fmt_frac(x0*x0)}−{_fmt_frac(x1*x1)}−{_fmt_frac(x2*x2)}", "substitute"),
                _step(f"B(X,X)={_fmt_frac(b_val)}", "result"),
                _step(f"gate: X0>0,B=1 = {str(on).lower()}", "gate"),
                _step(f"X∈H={answer}", "result"),
            )
            return _problem(question=question, steps=steps, answer=answer, stage=self.stage, problem_type=problem_type)

        if problem_type == "hyperboloid_distance":
            # V parametrized by rapidity k (same family as above, always
            # exactly on H) gives d(U,V)=ln(k) in closed form since
            # cosh(ln k) = (k+1/k)/2 = (k^2+1)/2k = B(U,V). Widens the
            # answer from a fixed "ln(2)" to ln(2)..ln(8).
            k = _choice(rng, self._K_VALUES)
            x0 = Fraction(k * k + 1, 2 * k)
            x1 = Fraction(k * k - 1, 2 * k)
            v = _triple(x0, x1, 0)
            b_uv = x0
            answer = f"ln({k})"
            question = _choice(
                rng,
                (
                    f"In $L$, find distance from $U=(1,0,0)$ to $V={v}$.",
                    f"Compute Lorentz distance for $U=(1,0,0)$, $V={v}$.",
                    f"Use $cosh(d)=B(U,V)$ for $U=(1,0,0)$, $V={v}$.",
                ),
            )
            steps = (
                _step(f"U=(1,0,0),V={v}", "given"),
                _step(f"B(U,V)=1·{_fmt_frac(x0)}−0−0", "product"),
                _step(f"B(U,V)={_fmt_frac(b_uv)}", "result"),
                _step(f"cosh(d)={_fmt_frac(b_uv)}", "formula"),
                _step(f"cosh(ln({k}))=({k}+1/{k})/2={_fmt_frac(b_uv)}", "check"),
                _step(f"d={answer}", "result"),
            )
            return _problem(question=question, steps=steps, answer=answer, stage=self.stage, problem_type=problem_type)

        if problem_type == "light_cone":
            # L=(hyp,leg,leg) from a real Pythagorean triple lands exactly
            # on the null cone (B(L,L)=0); perturbing one leg by +1 breaks
            # it. Both classes are reachable now instead of one fixed
            # null=true instance.
            want_null = rng.random() < 0.5
            leg1, leg2, hyp = _choice(rng, self._TRIPLES)
            if want_null:
                l1, l2 = leg1, leg2
            else:
                l1, l2 = leg1 + 1, leg2
            b_val = hyp * hyp - l1 * l1 - l2 * l2
            null = b_val == 0
            answer = "true" if null else "false"
            point = _triple(hyp, l1, l2)
            question = _choice(
                rng,
                (
                    f"Check $B(L,L)=0$ for $L={point}$.",
                    f"Evaluate null gate for $L={point}$.",
                    f"Is $L={point}$ on the light cone?",
                ),
            )
            steps = (
                _step(f"L={point}", "given"),
                _step(f"B(L,L)={_fmt_int(hyp)}²−{_fmt_int(l1)}²−{_fmt_int(l2)}²", "formula"),
                _step(
                    f"B(L,L)={_fmt_int(hyp * hyp)}−{_fmt_int(l1 * l1)}−{_fmt_int(l2 * l2)}={_fmt_int(b_val)}",
                    "result",
                ),
                _step(f"null={answer}", "gate"),
            )
            return _problem(question=question, steps=steps, answer=answer, stage=self.stage, problem_type=problem_type)

        if problem_type == "klein_chord":
            # Q=(a/c,b/c)*r for a Pythagorean triple (a,b,c) gives the CLEAN
            # identity |Q|²=r² exactly (since (a/c)²+(b/c)²=1); r<1 keeps Q
            # inside the disk (chord is a valid K-geodesic), r>=1 puts Q on
            # or outside the boundary (chord invalid). P=(0,0) stays the
            # trivially-inside basepoint.
            want_valid = rng.random() >= 0.5
            a, b, c = _choice(rng, self._TRIPLES)
            r = _choice(rng, (Fraction(1, 3), Fraction(1, 2), Fraction(2, 3))) if want_valid else _choice(
                rng, (Fraction(1, 1), Fraction(4, 3), Fraction(3, 2))
            )
            qx = Fraction(a, c) * r
            qy = Fraction(b, c) * r
            norm2 = r * r
            valid = norm2 < 1
            answer = "true" if valid else "false"
            q = _pair(qx, qy)
            question = _choice(
                rng,
                (
                    f"In $K$, check segment from $(0,0)$ to ${q}$.",
                    f"Check Klein chord gate for $P=(0,0)$, $Q={q}$.",
                    f"Is chord $PQ$ a $K$ geo for $Q={q}$?",
                ),
            )
            steps = (
                _step(f"P=(0,0),Q={q}", "given"),
                _step("|P|²=0<1", "gate"),
                _step(f"|Q|²={_base(qx)}²+{_base(qy)}²={_fmt_frac(qx * qx)}+{_fmt_frac(qy * qy)}", "square"),
                _step(f"|Q|²={_fmt_frac(norm2)}", "result"),
                _step(f"gate: P,Q∈K = {str(valid).lower()}", "gate"),
                _step(f"K_geo={answer}", "result"),
            )
            return _problem(question=question, steps=steps, answer=answer, stage=self.stage, problem_type=problem_type)

        if problem_type == "klein_boundary":
            # Same Q=(a/c,b/c)*r construction (|Q|²=r² exactly): r<1 is
            # strictly inside K (true), r>=1 is on/outside the boundary
            # (false). Widens the fixed boundary-only example.
            want_inside = rng.random() >= 0.5
            a, b, c = _choice(rng, self._TRIPLES)
            r = _choice(rng, (Fraction(1, 3), Fraction(1, 2), Fraction(2, 3))) if want_inside else _choice(
                rng, (Fraction(1, 1), Fraction(4, 3), Fraction(3, 2))
            )
            qx = Fraction(a, c) * r
            qy = Fraction(b, c) * r
            norm2 = r * r
            inside = norm2 < 1
            answer = "true" if inside else "false"
            q = _pair(qx, qy)
            question = _choice(
                rng,
                (
                    f"Check $Q∈K$ for $Q={q}$.",
                    f"Check Klein membership for point ${q}$.",
                    f"Evaluate $x²+y²<1$ in $K$ for ${q}$.",
                ),
            )
            steps = (
                _step(f"Q={q}", "given"),
                _step(f"|Q|²={_base(qx)}²+{_base(qy)}²={_fmt_frac(qx * qx)}+{_fmt_frac(qy * qy)}", "square"),
                _step(f"|Q|²={_fmt_frac(norm2)}", "result"),
                _step(f"gate: |Q|²<1 = {str(inside).lower()}", "gate"),
                _step(f"Q∈K={answer}", "result"),
            )
            return _problem(question=question, steps=steps, answer=answer, stage=self.stage, problem_type=problem_type)

        if problem_type == "klein_center_distance":
            # Klein distance from the centre is arctanh|Q| = ln((1+|Q|)/(1−|Q|))/2,
            # which is HALF the Poincare distance at the same coordinate -- the
            # whole point of keeping both models. With |Q|=(k−1)/(k+1) the log
            # argument is exactly k, so the answer is ln(k)/2 in closed form.
            k = _choice(rng, self._K_VALUES)
            norm = Fraction(k - 1, k + 1)
            qx, qy, _ = _disk_point(rng, (norm,))
            x2, y2 = qx * qx, qy * qy
            norm2 = x2 + y2
            one_plus = 1 + norm
            one_minus = 1 - norm
            answer = f"ln({k})/2"
            q = _pair(qx, qy)
            question = _choice(
                rng,
                (
                    f"In $K$, find $d(0,Q)$ for $Q={q}$.",
                    f"Compute Klein distance from $(0,0)$ to $Q={q}$.",
                    f"Use $d=ln((1+|Q|)/(1−|Q|))/2$ for $Q={q}$.",
                ),
            )
            steps = (
                _step(f"Q={q}", "given"),
                _step(f"|Q|²={_base(qx)}²+{_base(qy)}²={_fmt_frac(x2)}+{_fmt_frac(y2)}", "square"),
                _step(f"|Q|²={_fmt_frac(norm2)},|Q|={_fmt_frac(norm)}", "norm"),
                _step("d=ln((1+|Q|)/(1−|Q|))/2", "formula"),
                _step(f"1+|Q|={_fmt_frac(one_plus)},1−|Q|={_fmt_frac(one_minus)}", "substitute"),
                _step(f"d=ln({_fmt_frac(one_plus)}·{_fmt_frac(1 / one_minus)})/2", "reciprocal"),
                _step(f"d={answer}", "result"),
            )
            return _problem(question=question, steps=steps, answer=answer, stage=self.stage, problem_type=problem_type)

        raise ValueError(f"unsupported problem_type: {problem_type}")


@GeneratorRegistry.register("hyperbolic_model_conversion_64_10")
class HyperbolicModelConversionGenerator(_CurvedGeometryBase):
    @property
    def stage(self) -> str:
        return "64.10"

    @property
    def problem_types(self) -> List[str]:
        return [
            "poincare_to_hyperboloid",
            "hyperboloid_to_poincare",
            "poincare_to_klein",
            "round_trip_check",
            "boundary_conversion_reject",
        ]

    # The conversion formulas are rational in the coordinates, so a point built
    # as direction·t with a²+b²=c² stays in Q through every map: r²=t² exactly,
    # and every coordinate of the image is an exact fraction. The old branches
    # each hardcoded ONE instance of p=(1/3,0); this is the same mathematics
    # with the instance drawn.
    _CONVERSION_RADII = (
        Fraction(1, 2), Fraction(1, 3), Fraction(2, 3), Fraction(1, 4), Fraction(3, 4),
        Fraction(1, 5), Fraction(2, 5), Fraction(3, 5), Fraction(1, 6), Fraction(5, 6),
    )

    def _draw_disk_point(self, rng: random.Random) -> tuple[Fraction, Fraction]:
        return _disk_point(rng, self._CONVERSION_RADII)[:2]

    def generate(self, problem_type: Optional[str] = None, difficulty: float = 1.0, **kwargs) -> Problem:
        rng = kwargs.get("_rng", random)
        # boundary_conversion_reject is the degenerate lane and always answers
        # "undefined"; it stays reachable but is held to ~1/13 of draws so it
        # cannot dominate the answer distribution.
        problem_type = problem_type or rng.choices(self.problem_types, weights=(3, 3, 3, 3, 1), k=1)[0]

        if problem_type == "poincare_to_hyperboloid":
            px, py = self._draw_disk_point(rng)
            x2, y2 = px * px, py * py
            r2 = x2 + y2
            q = 1 - r2
            inv_q = 1 / q
            x0 = (1 + r2) / q
            x1 = 2 * px / q
            x2_coord = 2 * py / q
            answer = _triple(x0, x1, x2_coord)
            point = _pair(px, py)
            question = _choice(
                rng,
                (
                    f"Map $p={point}$ from $D$ to $L$.",
                    f"Find $X$ for $p={point}$.",
                    f"Compute $D→L$ for $p={point}$.",
                ),
            )
            steps = (
                _step(f"p=(x,y)={point}", "given"),
                _step(f"r²=x²+y²={_base(px)}²+{_base(py)}²={_fmt_frac(x2)}+{_fmt_frac(y2)}={_fmt_frac(r2)}", "square"),
                _step(f"q=1−r²=1−{_fmt_frac(r2)}={_fmt_frac(q)}", "denom"),
                _step(f"X0=(1+r²)/q={_fmt_frac(1 + r2)}·{_fmt_frac(inv_q)}={_fmt_frac(x0)}", "coord"),
                _step(f"X1=2x/q=2·{_par(px)}·{_fmt_frac(inv_q)}={_fmt_frac(x1)}", "coord"),
                _step(f"X2=2y/q=2·{_par(py)}·{_fmt_frac(inv_q)}={_fmt_frac(x2_coord)}", "coord"),
                _step(f"X={answer}", "result"),
            )
            return _problem(question=question, steps=steps, answer=answer, stage=self.stage, problem_type=problem_type)

        if problem_type == "hyperboloid_to_poincare":
            px, py = self._draw_disk_point(rng)
            r2 = px * px + py * py
            q = 1 - r2
            x0 = (1 + r2) / q
            x1 = 2 * px / q
            x2_coord = 2 * py / q
            shifted = x0 + 1
            inv_shift = 1 / shifted
            answer = _pair(px, py)
            xvec = _triple(x0, x1, x2_coord)
            question = _choice(
                rng,
                (
                    f"Map $X={xvec}$ from $L$ to $D$.",
                    f"Find $p$ for $X={xvec}$.",
                    f"Compute $L→D$ for $X={xvec}$.",
                ),
            )
            steps = (
                _step(f"X={xvec}", "given"),
                _step("p=(X1/(X0+1),X2/(X0+1))", "formula"),
                _step(f"X0+1={_fmt_frac(x0)}+1={_fmt_frac(shifted)}", "denom"),
                _step(f"px=X1/(X0+1)={_par(x1)}·{_fmt_frac(inv_shift)}={_fmt_frac(px)}", "coord"),
                _step(f"py=X2/(X0+1)={_par(x2_coord)}·{_fmt_frac(inv_shift)}={_fmt_frac(py)}", "coord"),
                _step(f"p={answer}", "result"),
            )
            return _problem(question=question, steps=steps, answer=answer, stage=self.stage, problem_type=problem_type)

        if problem_type == "poincare_to_klein":
            px, py = self._draw_disk_point(rng)
            x2, y2 = px * px, py * py
            r2 = x2 + y2
            denom = 1 + r2
            inv_denom = 1 / denom
            kx = 2 * px / denom
            ky = 2 * py / denom
            answer = _pair(kx, ky)
            point = _pair(px, py)
            question = _choice(
                rng,
                (
                    f"Map $p={point}$ from $D$ to $K$.",
                    f"Find $k$ for $p={point}$.",
                    f"Compute $D→K$ for $p={point}$.",
                ),
            )
            steps = (
                _step(f"p={point}", "given"),
                _step(f"r²={_base(px)}²+{_base(py)}²={_fmt_frac(x2)}+{_fmt_frac(y2)}={_fmt_frac(r2)}", "square"),
                _step("k=2p/(1+r²)", "formula"),
                _step(f"1+r²=1+{_fmt_frac(r2)}={_fmt_frac(denom)}", "denom"),
                _step(f"kx=2·{_par(px)}·{_fmt_frac(inv_denom)}={_fmt_frac(kx)}", "coord"),
                _step(f"ky=2·{_par(py)}·{_fmt_frac(inv_denom)}={_fmt_frac(ky)}", "coord"),
                _step(f"k={answer}", "result"),
            )
            return _problem(question=question, steps=steps, answer=answer, stage=self.stage, problem_type=problem_type)

        if problem_type == "round_trip_check":
            # The old branch answered a constant "true" and its gate could not
            # fail. This one carries the conversion through D→K and asks for the
            # DISTANCE, computed twice by two different formulas: the Poincare
            # radial distance ln((1+r)/(1−r)) and the Klein distance
            # ln((1+q)/(1−q))/2. They agree only if the conversion was right, so
            # the final line is a check that a wrong k would break.
            k = _choice(rng, _RAPIDITY_K)
            r = Fraction(k - 1, k + 1)
            r2 = r * r
            denom = 1 + r2
            q = 2 * r / denom
            one_plus_q, one_minus_q = 1 + q, 1 - q
            answer = f"ln({k})"
            point = _pair(r, 0)
            question = _choice(
                rng,
                (
                    f"Check $D→K$ preserves $d(0,·)$ for $p={point}$; report $d$.",
                    f"For $p={point}$, compute $d$ in $D$ and in $K$ after $D→K$.",
                    f"Find $d(0,p)$ from both the $D$ and the $K$ formula for $p={point}$.",
                ),
            )
            steps = (
                _step(f"p={point},r={_fmt_frac(r)}", "given"),
                _step(
                    f"d_D=ln((1+r)/(1−r))=ln({_fmt_frac(1 + r)}·{_fmt_frac(1 / (1 - r))})=ln({k})",
                    "distance",
                ),
                _step(f"1+r²=1+{_fmt_frac(r2)}={_fmt_frac(denom)}", "denom"),
                _step(f"q=2r/(1+r²)=2·{_fmt_frac(r)}·{_fmt_frac(1 / denom)}={_fmt_frac(q)}", "map"),
                _step(f"1+q={_fmt_frac(one_plus_q)},1−q={_fmt_frac(one_minus_q)}", "substitute"),
                _step(
                    f"d_K=ln((1+q)/(1−q))/2=ln({_fmt_frac(one_plus_q)}·{_fmt_frac(1 / one_minus_q)})/2=ln({k}²)/2",
                    "distance",
                ),
                _step(f"d_K=2ln({k})/2=ln({k})=d_D", "check"),
            )
            return _problem(question=question, steps=steps, answer=answer, stage=self.stage, problem_type=problem_type)

        if problem_type == "boundary_conversion_reject":
            a, b, c = _signed_direction(rng)
            px, py = Fraction(a, c), Fraction(b, c)
            x2, y2 = px * px, py * py
            r2 = x2 + y2
            point = _pair(px, py)
            question = _choice(
                rng,
                (
                    f"Can boundary point $p={point}$ map from $D$ to $L$?",
                    f"Check denominator for boundary point ${point}$.",
                    f"Evaluate $q=1−r²$ for point ${point}$.",
                ),
            )
            steps = (
                _step(f"p={point}", "given"),
                _step(f"r²={_base(px)}²+{_base(py)}²={_fmt_frac(x2)}+{_fmt_frac(y2)}", "square"),
                _step(f"r²={_fmt_frac(r2)}", "result"),
                _step(f"q=1−r²=1−{_fmt_frac(r2)}=0", "denom"),
                _step("gate: q≠0 = false", "gate"),
                _step("X=undefined", "result"),
            )
            return _problem(question=question, steps=steps, answer="undefined", stage=self.stage, problem_type=problem_type)

        raise ValueError(f"unsupported problem_type: {problem_type}")


@GeneratorRegistry.register("sphere_cone_calculus_geometry_64_11")
class SphereConeCalculusGeometryGenerator(_CurvedGeometryBase):
    @property
    def stage(self) -> str:
        return "64.11"

    # Integer points on integer-radius spheres: x²+y²+z²=R². Every one of these
    # is an exact lattice point, so the tangent plane px·x+py·y+pz·z=R² has
    # integer coefficients and no rounding enters the derivation.
    _SPHERE_POINTS = (
        (3, 4, 0, 5), (0, 3, 4, 5), (4, 0, 3, 5),
        (1, 2, 2, 3), (2, 1, 2, 3), (2, 2, 1, 3),
        (2, 3, 6, 7), (6, 2, 3, 7), (3, 6, 2, 7),
        (1, 4, 8, 9), (8, 1, 4, 9), (4, 4, 7, 9),
        (2, 6, 9, 11), (6, 9, 2, 11), (6, 6, 7, 11),
        (5, 12, 0, 13), (3, 4, 12, 13), (0, 5, 12, 13),
        (8, 9, 12, 17), (1, 12, 12, 17), (15, 8, 0, 17),
    )
    # (r,h,ell) with r²+h²=ell², including degenerate r=0 needles.
    _CONE_TRIPLES = (
        (3, 4, 5), (4, 3, 5), (6, 8, 10), (5, 12, 13), (12, 5, 13),
        (8, 15, 17), (15, 8, 17), (9, 12, 15), (7, 24, 25), (20, 21, 29),
        (0, 5, 5), (0, 7, 7), (0, 9, 9),
    )
    # Angles whose sine and cosine are exact rationals (0, ±1), so the
    # parameter point stays in Z.
    _AXIS_ANGLES = (Fraction(0), Fraction(1, 2), Fraction(1), Fraction(3, 2))

    @staticmethod
    def _exact_trig(angle: Fraction) -> tuple[int, int]:
        """(sin, cos) for angle·π when angle is a multiple of 1/2."""
        table = {Fraction(0): (0, 1), Fraction(1, 2): (1, 0), Fraction(1): (0, -1), Fraction(3, 2): (-1, 0)}
        return table[angle % 2]

    @property
    def problem_types(self) -> List[str]:
        return ["sphere_tangent_plane", "sphere_area_volume", "cone_section_area", "cone_lateral_area", "sphere_parameter_point", "degenerate_cone"]

    def generate(self, problem_type: Optional[str] = None, difficulty: float = 1.0, **kwargs) -> Problem:
        rng = kwargs.get("_rng", random)
        # degenerate_cone always answers 0 (that is the point of it); it stays
        # reachable but is held to ~1/16 of draws.
        problem_type = problem_type or rng.choices(self.problem_types, weights=(3, 3, 3, 3, 3, 1), k=1)[0]

        if problem_type == "sphere_tangent_plane":
            px, py, pz, radius = _choice(rng, self._SPHERE_POINTS)
            if px and rng.random() < 0.5:
                px = -px
            if py and rng.random() < 0.5:
                py = -py
            if pz and rng.random() < 0.5:
                pz = -pz
            r2 = radius * radius
            point = _triple(px, py, pz)
            answer = f"{_linear_terms((px, py, pz), ('x', 'y', 'z'))}={_fmt_int(r2)}"
            question = _choice(
                rng,
                (
                    f"Find the tangent plane to $x²+y²+z²={r2}$ at $P={point}$.",
                    f"Compute tangent plane for $R={radius}$ at ${point}$.",
                    f"Use gradient normal for $x²+y²+z²={r2}$, $P={point}$.",
                ),
            )
            expanded = "+".join(
                f"{_par(2 * coeff)}({name}−{_par(coeff)})"
                for coeff, name in zip((px, py, pz), ("x", "y", "z"))
            )
            steps = (
                _step(f"F=x²+y²+z²−{_fmt_int(r2)}", "given"),
                _step("g=(2x,2y,2z)", "grad"),
                _step(f"g(P)={_triple(2 * px, 2 * py, 2 * pz)}", "eval"),
                _step(f"{expanded}=0", "plane"),
                _step(f"{_linear_terms((2 * px, 2 * py, 2 * pz), ('x', 'y', 'z'))}−{_fmt_int(2 * r2)}=0", "expand"),
                _step(f"{answer}", "result"),
            )
            return _problem(question=question, steps=steps, answer=answer, stage=self.stage, problem_type=problem_type)

        if problem_type == "sphere_area_volume":
            radius = rng.randint(0, 12)
            surface = 4 * radius * radius
            volume = Fraction(4 * radius**3, 3)
            answer = f"S={_fmt_pi(surface)},V={_fmt_pi(volume)}"
            question = _choice(
                rng,
                (
                    f"Find $S,V$ for $R={radius}$.",
                    f"$R={radius}$. Compute $S$ and $V$.",
                    f"Use $S,V$ formula for $R={radius}$.",
                ),
            )
            steps = (
                _step(f"R={_fmt_int(radius)}", "given"),
                _step("S=4πR²", "formula"),
                _step(f"S=4·{_fmt_int(radius)}²π=4·{_fmt_int(radius * radius)}π={_fmt_pi(surface)}", "area"),
                _step("V=(4/3)πR³", "formula"),
                _step(f"V=(4/3)·{_fmt_int(radius)}³π=(4/3)·{_fmt_int(radius ** 3)}π={_fmt_pi(volume)}", "vol"),
            )
            return _problem(question=question, steps=steps, answer=answer, stage=self.stage, problem_type=problem_type)

        if problem_type == "cone_section_area":
            z = rng.randint(0, 14)
            area = z * z
            question = _choice(
                rng,
                (
                    f"For $x²+y²=z²$, find section area at $z={z}$.",
                    f"Cut $x²+y²=z²$ by plane $z={z}$. Find area.",
                    f"Find section area at $z={z}$.",
                ),
            )
            steps = (
                _step("x²+y²=z²", "given"),
                _step(f"z={_fmt_int(z)}", "height"),
                _step(f"x²+y²={_fmt_int(z)}²={_fmt_int(area)}", "section"),
                _step(f"r={_fmt_int(z)}", "radius"),
                _step("area=πr²", "formula"),
                _step(f"area=π·{_fmt_int(area)}={_fmt_pi(area)}", "result"),
            )
            return _problem(question=question, steps=steps, answer=_fmt_pi(area), stage=self.stage, problem_type=problem_type)

        if problem_type == "cone_lateral_area":
            r, h, ell = _choice(rng, self._CONE_TRIPLES)
            lateral = r * ell
            question = _choice(
                rng,
                (
                    f"Find lateral area with $r={r}$ and $h={h}$.",
                    f"$r={r}$, $h={h}$. Compute lateral area.",
                    f"Use slant height for $r={r}$, $h={h}$.",
                ),
            )
            steps = (
                _step(f"r={_fmt_int(r)},h={_fmt_int(h)}", "given"),
                _step("ell²=r²+h²", "formula"),
                _step(f"ell²={_fmt_int(r*r)}+{_fmt_int(h*h)}={_fmt_int(ell*ell)}", "square"),
                _step(f"ell={_fmt_int(ell)}", "sqrt"),
                _step("L=πr·ell", "formula"),
                _step(f"L=π·{_fmt_int(r)}·{_fmt_int(ell)}={_fmt_pi(lateral)}", "result"),
            )
            return _problem(question=question, steps=steps, answer=_fmt_pi(lateral), stage=self.stage, problem_type=problem_type)

        if problem_type == "sphere_parameter_point":
            radius = rng.randint(1, 9)
            phi = _choice(rng, self._AXIS_ANGLES[:3])  # phi ranges over [0,π]
            theta = _choice(rng, self._AXIS_ANGLES)
            sin_phi, cos_phi = self._exact_trig(phi)
            sin_theta, cos_theta = self._exact_trig(theta)
            x = radius * sin_phi * cos_theta
            y = radius * sin_phi * sin_theta
            z = radius * cos_phi
            answer = _triple(x, y, z)
            params = f"R={radius}$, $phi={_fmt_pi(phi)}$, $θ={_fmt_pi(theta)}"
            question = _choice(
                rng,
                (
                    f"Check parameter point $R={radius},phi={_fmt_pi(phi)},θ={_fmt_pi(theta)}$.",
                    f"Evaluate coordinates for ${params}$.",
                    f"Find parameter point with ${params}$.",
                ),
            )
            steps = (
                _step(f"R={_fmt_int(radius)},phi={_fmt_pi(phi)},θ={_fmt_pi(theta)}", "given"),
                _step(f"sin(phi)={_fmt_int(sin_phi)},cos(phi)={_fmt_int(cos_phi)}", "eval"),
                _step(f"sin(θ)={_fmt_int(sin_theta)},cos(θ)={_fmt_int(cos_theta)}", "eval"),
                _step(f"x=Rsin(phi)cos(θ)={_fmt_int(radius)}·{_par(sin_phi)}·{_par(cos_theta)}={_fmt_int(x)}", "coord"),
                _step(f"y=Rsin(phi)sin(θ)={_fmt_int(radius)}·{_par(sin_phi)}·{_par(sin_theta)}={_fmt_int(y)}", "coord"),
                _step(f"z=Rcos(phi)={_fmt_int(radius)}·{_par(cos_phi)}={_fmt_int(z)}", "coord"),
                _step(f"(x,y,z)={answer}", "result"),
            )
            return _problem(question=question, steps=steps, answer=answer, stage=self.stage, problem_type=problem_type)

        if problem_type == "degenerate_cone":
            r = rng.randint(1, 12)
            question = _choice(
                rng,
                (
                    f"Find $V$ for $r={r}$, $h=0$.",
                    f"Check $V$ gate for $h=0$ and $r={r}$.",
                    f"$r={r},h=0$. Compute $V=πr²h/3$.",
                ),
            )
            steps = (
                _step(f"r={_fmt_int(r)},h=0", "given"),
                _step("V=πr²h/3", "formula"),
                _step(f"V=π·{_fmt_int(r)}²·0/3=π·{_fmt_int(r * r)}·0/3", "substitute"),
                _step("V=0", "result"),
            )
            return _problem(question=question, steps=steps, answer="0", stage=self.stage, problem_type=problem_type)

        raise ValueError(f"unsupported problem_type: {problem_type}")


@GeneratorRegistry.register("curved_geometry_assembly_64_13")
class CurvedGeometryAssemblyGenerator(_CurvedGeometryBase):
    @property
    def stage(self) -> str:
        return "64.13"

    @property
    def problem_types(self) -> List[str]:
        return ["poincare_to_distance", "sphere_excess_area", "cone_section_volume", "projective_parallel_verdict"]

    # Rapidity parametrization shared with 64.9's hyperboloid_distance: for
    # integer k, the Poincare-disk point p=((k-1)/(k+1),0) maps to Lorentz
    # X0=(k^2+1)/(2k) EXACTLY (an identity, not a coincidence), so
    # cosh(d)=B(O,X)=X0 gives d=ln(k) in closed form for any k -- widens the
    # fixed p=(1/3,0)->ln(2) instance to a real ln(2)..ln(8) family.
    _K_VALUES = (2, 3, 4, 5, 6, 7, 8)
    # Fractions of pi (each strictly in (0,pi)) used to build a genuine
    # spherical triangle: any three drawn with sum>pi is a valid triangle.
    _ANGLE_FRACS = (
        Fraction(1, 6), Fraction(1, 4), Fraction(1, 3), Fraction(1, 2),
        Fraction(2, 3), Fraction(3, 4), Fraction(5, 6),
    )
    # Line directions (a,b) for the projective assembly: two lines sharing a
    # direction are parallel (meet at z=0 exactly); two with different
    # directions intersect at a finite affine point.
    _LINE_DIRECTIONS = ((1, 0), (0, 1), (1, 1), (1, -1), (2, 1), (1, 2))

    def generate(self, problem_type: Optional[str] = None, difficulty: float = 1.0, **kwargs) -> Problem:
        rng = kwargs.get("_rng", random)
        problem_type = problem_type or rng.choice(self.problem_types)

        if problem_type == "poincare_to_distance":
            k = _choice(rng, self._K_VALUES)
            r = Fraction(k - 1, k + 1)
            r2 = r * r
            q = 1 - r2
            x0 = (1 + r2) / q
            x1 = 2 * r / q
            point = _pair(r, 0)
            xvec = _triple(x0, x1, 0)
            answer = f"ln({k})"
            question = _choice(
                rng,
                (
                    f"Map $p={point}$ to $L$, then find distance from $O=(1,0,0)$.",
                    f"Use model conversion for $p={point}$, then compute $d(O,X)$.",
                    f"Find $d(O,X)$ after $D→L$ for ${point}$.",
                ),
            )
            steps = (
                _step(f"p={point}", "given"),
                _step(f"r²={_fmt_frac(r2)},q=1−r²={_fmt_frac(q)}", "denom"),
                _step("X=((1+r²)/q,2x/q,2y/q)", "convert"),
                _step(f"X={xvec}", "result"),
                _step("O=(1,0,0)", "given"),
                _step(f"B(O,X)={_fmt_frac(x0)}", "product"),
                _step(f"cosh(d)={_fmt_frac(x0)}", "formula"),
                _step(f"d={answer}", "result"),
            )
            return _problem(question=question, steps=steps, answer=answer, stage=self.stage, problem_type=problem_type)

        if problem_type == "sphere_excess_area":
            while True:
                angle_a, angle_b, angle_c = (
                    _choice(rng, self._ANGLE_FRACS),
                    _choice(rng, self._ANGLE_FRACS),
                    _choice(rng, self._ANGLE_FRACS),
                )
                total = angle_a + angle_b + angle_c
                if total > 1:
                    break
            excess = total - 1
            radius = rng.randint(1, 6)
            area = radius * radius * excess
            question = _choice(
                rng,
                (
                    f"On $S$ radius ${radius}$, angles ${_fmt_pi(angle_a)},{_fmt_pi(angle_b)},{_fmt_pi(angle_c)}$ form a triangle. Find area.",
                    f"Compute $S$ area for $R={radius}$ and angles ${_fmt_pi(angle_a)},{_fmt_pi(angle_b)},{_fmt_pi(angle_c)}$.",
                    f"Find $R²E$ for angles ${_fmt_pi(angle_a)},{_fmt_pi(angle_b)},{_fmt_pi(angle_c)}$, $R={radius}$.",
                ),
            )
            steps = (
                _step(f"A={_fmt_pi(angle_a)},B={_fmt_pi(angle_b)},C={_fmt_pi(angle_c)}", "given"),
                _step(f"sum={_fmt_pi(angle_a)}+{_fmt_pi(angle_b)}+{_fmt_pi(angle_c)}={_fmt_pi(total)}", "sum"),
                _step("E=sum−π", "formula"),
                _step(f"E={_fmt_pi(excess)}", "result"),
                _step(f"R={_fmt_int(radius)}", "given"),
                _step("area=R²E", "formula"),
                _step(f"area={_fmt_int(radius * radius)}·{_fmt_pi(excess)}={_fmt_pi(area)}", "result"),
            )
            return _problem(question=question, steps=steps, answer=_fmt_pi(area), stage=self.stage, problem_type=problem_type)

        if problem_type == "cone_section_volume":
            height = 0 if rng.random() < 1 / 8 else rng.randint(1, 9)
            volume = Fraction(height ** 3, 3)
            question = _choice(
                rng,
                (
                    f"$x²+y²=z²$ is cut at $z={height}$; find $V$ from $z=0$ to $z={height}$.",
                    f"Use section at height ${height}$ to compute $V$.",
                    f"For $x²+y²=z²$, compute $V$ below $z={height}$.",
                ),
            )
            steps = (
                _step("x²+y²=z²", "given"),
                _step(f"z={_fmt_int(height)}", "height"),
                _step(f"r={_fmt_int(height)},h={_fmt_int(height)}", "dims"),
                _step("V=πr²h/3", "formula"),
                _step(f"V=π·{_fmt_int(height * height)}·{_fmt_int(height)}/3", "substitute"),
                _step(f"V={_fmt_pi(volume)}", "result"),
            )
            return _problem(question=question, steps=steps, answer=_fmt_pi(volume), stage=self.stage, problem_type=problem_type)

        if problem_type == "projective_parallel_verdict":
            a1, b1 = _choice(rng, self._LINE_DIRECTIONS)
            c1 = rng.randint(-6, 6)
            parallel = rng.random() < 0.5
            if parallel:
                a2, b2 = a1, b1
                c2 = c1
                while c2 == c1:
                    c2 = rng.randint(-6, 6)
            else:
                while True:
                    a2, b2 = _choice(rng, self._LINE_DIRECTIONS)
                    if a1 * b2 - a2 * b1 != 0:
                        break
                c2 = rng.randint(-6, 6)
            cross_x = b1 * c2 - b2 * c1
            cross_y = c1 * a2 - c2 * a1
            cross_z = a1 * b2 - a2 * b1
            l_vec = _triple(a1, b1, -c1)
            m_vec = _triple(a2, b2, -c2)
            question = _choice(
                rng,
                (
                    f"Lines $l={l_vec}$ and $m={m_vec}$ meet where? Convert to affine verdict.",
                    f"Use intersection of $l={l_vec}$, $m={m_vec}$ to classify affine relation.",
                    f"Find affine verdict from lines $l={l_vec}$, $m={m_vec}$.",
                ),
            )
            base_steps = (
                _step(f"l={l_vec},m={m_vec}", "given"),
                _step(f"P=l×m=({_fmt_int(cross_x)},{_fmt_int(cross_y)},{_fmt_int(cross_z)})", "cross"),
                _step(f"z={_fmt_int(cross_z)}", "coord"),
                _step("ch:z≠0", "chart"),
            )
            if cross_z == 0:
                steps = base_steps + (
                    _step("gate: z≠0 = false", "gate"),
                    _step("affine_P=undefined", "result"),
                    _step("verdict=parallel", "result"),
                )
                answer = "parallel"
            else:
                x = Fraction(cross_x, cross_z)
                y = Fraction(cross_y, cross_z)
                answer = _pair(x, y)
                steps = base_steps + (
                    _step("gate: z≠0 = true", "gate"),
                    _step(f"affine_P={answer}", "result"),
                    _step(f"verdict={answer}", "result"),
                )
            return _problem(question=question, steps=steps, answer=answer, stage=self.stage, problem_type=problem_type)

        raise ValueError(f"unsupported problem_type: {problem_type}")
