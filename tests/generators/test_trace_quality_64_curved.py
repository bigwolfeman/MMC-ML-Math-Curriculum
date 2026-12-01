"""Trace-quality gates for stages 64.7-64.12 (curved geometry + transforms).

Certification on these stages is C1 "symbolic answer matches metadata", where
both sides come from the generator -- it cannot catch wrong arithmetic. So every
branch below is re-derived INDEPENDENTLY: the drawn values are parsed back out
of the question text and the answer is recomputed in plain Python. If a
generator and its oracle ever agree on a wrong value, these tests disagree.

Three properties are gated for all six stages:

  * saturation -- distinct questions must keep growing with the sample count,
    and the answer set must be wide. A generator that reverts to a fixed pool
    of instances fails here even if its arithmetic is right.
  * one minus glyph -- U+2212 everywhere in question, trace and answer.
  * no answer atom that the trace never mentions.
"""

import random
import re
from collections import Counter
from fractions import Fraction

import pytest

from olympiad_data.core.text_norm import fold_dashes
from olympiad_data.generators.geometry import curved_geometry_bridge  # noqa: F401
from olympiad_data.generators.geometry import transform_selection_bridge  # noqa: F401
from olympiad_data.generators.registry import GeneratorRegistry

STAGES = {
    "64.7": "spherical_radian_geometry_64_7",
    "64.8": "hyperbolic_disk_half_plane_64_8",
    "64.9": "lorentz_klein_model_64_9",
    "64.10": "hyperbolic_model_conversion_64_10",
    "64.11": "sphere_cone_calculus_geometry_64_11",
    "64.12": "transform_selection_bridge_64_12",
}

_ATOM = re.compile(r"-?\d+(?:/\d+)?")
_ASCII_MINUS = re.compile(r"(?<![A-Za-z_])-\d")


# --------------------------------------------------------------------------
# parsing helpers -- these read the QUESTION, never the generator's internals
# --------------------------------------------------------------------------
def _frac(text: str) -> Fraction:
    return Fraction(fold_dashes(text.strip()))


def _pi(text: str) -> Fraction:
    """Coefficient of pi in `π`, `3π`, `π/12`, `5π/12`, `−π/4`, `0`."""
    text = fold_dashes(text.strip())
    if "π" not in text:
        return Fraction(text)
    match = re.fullmatch(r"(-?)(\d*)π(?:/(\d+))?", text)
    assert match, text
    sign = -1 if match.group(1) else 1
    numerator = int(match.group(2)) if match.group(2) else 1
    denominator = int(match.group(3)) if match.group(3) else 1
    return sign * Fraction(numerator, denominator)


def _num_groups(text: str) -> list[tuple[Fraction, ...]]:
    """Every parenthesised list of exact rationals in `text`.

    Groups that are not numeric -- `(x1,x2,x3,x4)`, `d(0,·)` -- are skipped, so
    a template can name its coordinates without confusing the parser.
    """
    groups = []
    for body in re.findall(r"\(([^()]*)\)", fold_dashes(text)):
        try:
            groups.append(tuple(Fraction(part.strip()) for part in body.split(",")))
        except (ValueError, ZeroDivisionError):
            continue
    return groups


def _tuple(text: str) -> tuple[Fraction, ...]:
    """First parenthesised list of exact rationals in `text`."""
    return _num_groups(text)[0]


def _draw(stage: str, problem_type: str, seed: int):
    return GeneratorRegistry.get(STAGES[stage]).generate(problem_type=problem_type, _rng=random.Random(seed))


def _trace(problem) -> str:
    return "\n".join(step.content for step in problem.steps)


# --------------------------------------------------------------------------
# saturation: the defect that made these stages fixed pools
# --------------------------------------------------------------------------
@pytest.mark.parametrize("stage", sorted(STAGES))
def test_stage64_question_space_keeps_growing(stage):
    gen = GeneratorRegistry.get(STAGES[stage])
    q40 = {gen.generate(_rng=random.Random(s)).question_template for s in range(40)}
    q600 = {gen.generate(_rng=random.Random(s)).question_template for s in range(600)}
    # 64.7/64.8/64.10/64.12 measured 20->24, 25->30, 13->15 and 16->18 before
    # this rewrite: a fixed pool, not a problem space.
    assert len(q600) >= 5 * len(q40), (stage, len(q40), len(q600))


@pytest.mark.parametrize("stage", sorted(STAGES))
def test_stage64_answer_space_is_wide(stage):
    gen = GeneratorRegistry.get(STAGES[stage])
    answers = Counter(str(gen.generate(_rng=random.Random(s)).answer) for s in range(600))
    assert len(answers) >= 20, (stage, answers.most_common(8))
    # No single answer string may be guessable-common. Verdict lanes are real
    # mathematics, so they stay -- they are just held to a minority share.
    assert answers.most_common(1)[0][1] / 600 <= 0.25, (stage, answers.most_common(3))


# --------------------------------------------------------------------------
# notation and derivability
# --------------------------------------------------------------------------
@pytest.mark.parametrize("stage", sorted(STAGES))
def test_stage64_uses_one_minus_glyph(stage):
    gen = GeneratorRegistry.get(STAGES[stage])
    for seed in range(300):
        problem = gen.generate(_rng=random.Random(seed))
        for surface in (problem.question_template, _trace(problem), problem.answer):
            assert not _ASCII_MINUS.search(surface), (stage, seed, surface)


@pytest.mark.parametrize("stage", sorted(STAGES))
def test_stage64_answer_atoms_appear_in_the_trace(stage):
    """No value may debut inside the answer block."""
    gen = GeneratorRegistry.get(STAGES[stage])
    for seed in range(300):
        problem = gen.generate(_rng=random.Random(seed))
        trace_atoms = set(_ATOM.findall(fold_dashes(_trace(problem))))
        for atom in _ATOM.findall(fold_dashes(problem.answer)):
            if "/" not in atom and len(atom.lstrip("-")) <= 1:
                continue  # single digits collide by chance; not evidence
            assert atom in trace_atoms, (stage, seed, atom, problem.answer, _trace(problem))


# --------------------------------------------------------------------------
# 64.7 -- spherical radian geometry
# --------------------------------------------------------------------------
def test_64_7_excess_is_angle_sum_minus_pi():
    for seed in range(300):
        p = _draw("64.7", "excess_from_degrees", seed)
        degrees = [int(d) for d in re.findall(r"(\d+)°", p.question_template)]
        assert len(degrees) == 3
        assert sum(degrees) > 180  # otherwise it is not a spherical triangle
        assert _pi(p.answer) == Fraction(sum(degrees), 180) - 1


def test_64_7_arc_length_and_area_recompute():
    for seed in range(300):
        p = _draw("64.7", "arc_length_radian", seed)
        radius = int(re.search(r"(?:radius \$|R=)(\d+)", p.question_template).group(1))
        theta = _pi(re.search(r"(?:angle \$|θ=)([^$,]+)", p.question_template).group(1))
        assert _pi(p.answer) == radius * theta

        p = _draw("64.7", "area_from_excess", seed)
        radius = int(re.search(r"(?:radius \$|R=)(\d+)", p.question_template).group(1))
        excess = _pi(re.search(r"E=([^$,]+)", p.question_template).group(1))
        assert _pi(p.answer) == radius * radius * excess


def test_64_7_uniqueness_gate_follows_the_dot_product():
    verdicts = set()
    for seed in range(300):
        p = _draw("64.7", "antipodal_not_unique", seed)
        pt_p, pt_q = re.findall(r"\(([^()]*)\)", fold_dashes(p.question_template))[:2]
        vec_p = [Fraction(v) for v in pt_p.split(",")]
        vec_q = [Fraction(v) for v in pt_q.split(",")]
        assert sum(v * v for v in vec_p) == 1  # both are genuinely on the sphere
        assert sum(v * v for v in vec_q) == 1
        dot = sum(a * b for a, b in zip(vec_p, vec_q))
        assert p.answer == ("false" if dot == -1 else "true")
        verdicts.add(p.answer)
    assert verdicts == {"true", "false"}


# --------------------------------------------------------------------------
# 64.8 -- Poincare disk and upper half-plane
# --------------------------------------------------------------------------
def test_64_8_radial_and_diameter_distances_recompute():
    for seed in range(300):
        p = _draw("64.8", "disk_radial_distance", seed)
        r = _frac(re.search(r"-?\d+/\d+", fold_dashes(p.question_template)).group(0))
        assert p.answer == f"ln({(1 + r) / (1 - r)})"

        p = _draw("64.8", "disk_diameter_distance", seed)
        radii = re.findall(r"-?\d+/\d+", fold_dashes(p.question_template))
        v = max(Fraction(x) for x in radii)
        t = 2 * v / (1 + v * v)
        assert p.answer == f"ln({(1 + t) / (1 - t)})"


def test_64_8_half_plane_distance_is_the_log_ratio():
    for seed in range(300):
        p = _draw("64.8", "upper_half_plane_distance", seed)
        heights = [int(m or 1) for m in re.findall(r"(?<![A-Za-z])(\d*)i(?![A-Za-z])", p.question_template)][:2]
        assert len(heights) == 2
        ratio = Fraction(max(heights), min(heights))
        assert p.answer == f"ln({ratio})"


def test_64_8_defect_and_area_recompute():
    for seed in range(300):
        p = _draw("64.8", "hyperbolic_defect", seed)
        triple = re.search(r"(\d*π(?:/\d+)?),(\d*π(?:/\d+)?),(\d*π(?:/\d+)?)", p.question_template)
        total = sum(_pi(a) for a in triple.groups()[:3])
        assert total < 1  # a hyperbolic triangle has angle sum below pi
        assert _pi(p.answer) == 1 - total

        p = _draw("64.8", "area_from_defect", seed)
        curvature = int(re.search(r"K=(-?\d+)", fold_dashes(p.question_template)).group(1))
        defect = _pi(re.search(r"δ=([^$,]+)", p.question_template).group(1))
        assert curvature < 0
        assert _pi(p.answer) == defect / abs(curvature)


def test_64_8_gates_are_decided_not_asserted():
    for seed in range(200):
        p = _draw("64.8", "disk_boundary_reject", seed)
        point = _tuple(p.question_template)
        assert p.answer == ("true" if sum(v * v for v in point) < 1 else "false")

        p = _draw("64.8", "orthogonal_circle_geodesic", seed)
        center = _frac(re.search(r"(?:center \$?\(?|c=)([^,$)]+)", p.question_template).group(1))
        rho = _frac(re.search(r"(?:radius |rho=)\$?([^,$.]+)", p.question_template).group(1))
        assert p.answer == ("true" if center * center == rho * rho + 1 else "false")


# --------------------------------------------------------------------------
# 64.9 -- Lorentz hyperboloid and Klein model
# --------------------------------------------------------------------------
def test_64_9_hyperboloid_distance_matches_the_lorentz_form():
    for seed in range(300):
        p = _draw("64.9", "hyperboloid_distance", seed)
        v = _tuple(p.question_template.split("V=")[1])
        assert v[0] * v[0] - v[1] * v[1] - v[2] * v[2] == 1  # V really is on H
        k = int(re.fullmatch(r"ln\((\d+)\)", p.answer).group(1))
        # cosh(d) = B(U,V) = V0 with U=(1,0,0); cosh(ln k) = (k+1/k)/2
        assert (Fraction(k) + Fraction(1, k)) / 2 == v[0]


def test_64_9_klein_centre_distance_is_half_the_poincare_one():
    for seed in range(300):
        p = _draw("64.9", "klein_center_distance", seed)
        q = _num_groups(p.question_template)[-1]  # one template also names the origin
        norm2 = sum(v * v for v in q)
        norm = Fraction(*_int_sqrt_pair(norm2))
        k = int(re.fullmatch(r"ln\((\d+)\)/2", p.answer).group(1))
        assert (1 + norm) / (1 - norm) == k


def _int_sqrt_pair(value: Fraction) -> tuple[int, int]:
    from math import isqrt

    numerator, denominator = isqrt(value.numerator), isqrt(value.denominator)
    assert numerator * numerator == value.numerator and denominator * denominator == value.denominator
    return numerator, denominator


def test_64_9_null_and_membership_gates_are_computed():
    for seed in range(200):
        p = _draw("64.9", "light_cone", seed)
        vec = _tuple(p.question_template)
        assert p.answer == ("true" if vec[0] ** 2 - vec[1] ** 2 - vec[2] ** 2 == 0 else "false")

        p = _draw("64.9", "hyperboloid_membership", seed)
        vec = _tuple(p.question_template)
        on = vec[0] ** 2 - vec[1] ** 2 - vec[2] ** 2 == 1 and vec[0] > 0
        assert p.answer == ("true" if on else "false")


# --------------------------------------------------------------------------
# 64.10 -- model conversion
# --------------------------------------------------------------------------
def test_64_10_conversions_recompute_in_both_directions():
    for seed in range(300):
        p = _draw("64.10", "poincare_to_hyperboloid", seed)
        x, y = _tuple(p.question_template)
        r2 = x * x + y * y
        q = 1 - r2
        assert _tuple(p.answer) == ((1 + r2) / q, 2 * x / q, 2 * y / q)

        p = _draw("64.10", "hyperboloid_to_poincare", seed)
        x0, x1, x2 = _tuple(p.question_template)
        assert x0 * x0 - x1 * x1 - x2 * x2 == 1  # the given point is on L
        assert _tuple(p.answer) == (x1 / (x0 + 1), x2 / (x0 + 1))

        p = _draw("64.10", "poincare_to_klein", seed)
        x, y = _tuple(p.question_template)
        denominator = 1 + x * x + y * y
        assert _tuple(p.answer) == (2 * x / denominator, 2 * y / denominator)


def test_64_10_round_trip_distance_agrees_with_both_models():
    for seed in range(300):
        p = _draw("64.10", "round_trip_check", seed)
        r = _num_groups(p.question_template)[0][0]
        k = int(re.fullmatch(r"ln\((\d+)\)", p.answer).group(1))
        assert (1 + r) / (1 - r) == k  # Poincare radial distance
        q = 2 * r / (1 + r * r)
        assert (1 + q) / (1 - q) == k * k  # Klein distance is half the log


def test_64_10_boundary_points_are_genuinely_on_the_boundary():
    for seed in range(200):
        p = _draw("64.10", "boundary_conversion_reject", seed)
        point = _tuple(p.question_template)
        assert sum(v * v for v in point) == 1
        assert p.answer == "undefined"


# --------------------------------------------------------------------------
# 64.11 -- sphere and cone calculus
# --------------------------------------------------------------------------
def test_64_11_tangent_plane_contains_the_point_and_is_normal_to_it():
    seen = set()
    for seed in range(300):
        p = _draw("64.11", "sphere_tangent_plane", seed)
        point = _tuple(p.question_template)
        coefficients = {"x": 0, "y": 0, "z": 0}
        lhs, rhs = fold_dashes(p.answer).split("=")
        for sign, magnitude, name in re.findall(r"([+-]?)(\d*)([xyz])", lhs):
            coefficients[name] = int(f"{sign}{magnitude or 1}")
        total = sum(coefficients[n] * v for n, v in zip("xyz", point))
        assert total == int(rhs)  # P lies on its own tangent plane
        # the plane's normal is the radius vector, i.e. exactly P
        assert tuple(coefficients[n] for n in "xyz") == tuple(int(v) for v in point)
        assert sum(v * v for v in point) == int(rhs)  # P is on the sphere
        seen.add(p.answer)
    assert len(seen) >= 20


def test_64_11_measures_recompute():
    for seed in range(300):
        p = _draw("64.11", "sphere_area_volume", seed)
        radius = int(re.search(r"R=(\d+)", p.question_template).group(1))
        surface, volume = p.answer.split(",")
        assert _pi(surface.split("=")[1]) == 4 * radius * radius
        assert _pi(volume.split("=")[1]) == Fraction(4 * radius**3, 3)

        p = _draw("64.11", "cone_section_area", seed)
        z = int(re.search(r"z=(\d+)", p.question_template).group(1))
        assert _pi(p.answer) == z * z

        p = _draw("64.11", "cone_lateral_area", seed)
        r = int(re.search(r"r=(\d+)", p.question_template).group(1))
        h = int(re.search(r"h=(\d+)", p.question_template).group(1))
        slant = round((r * r + h * h) ** 0.5)
        assert slant * slant == r * r + h * h
        assert _pi(p.answer) == r * slant


def test_64_11_parameter_point_is_on_its_sphere():
    for seed in range(300):
        p = _draw("64.11", "sphere_parameter_point", seed)
        radius = int(re.search(r"R=(\d+)", p.question_template).group(1))
        point = _tuple(p.answer)
        assert sum(v * v for v in point) == radius * radius


# --------------------------------------------------------------------------
# 64.12 -- transformation family selection
# --------------------------------------------------------------------------
def _matrix_from(text: str) -> tuple[int, ...]:
    body = re.search(r"\[\[(.*?)\]\]", fold_dashes(text)).group(1)
    return tuple(int(v) for v in re.findall(r"-?\d+", body))


def test_64_12_cross_ratio_recomputes():
    values = set()
    for seed in range(300):
        p = _draw("64.12", "cross_ratio_pgl", seed)
        x1, x2, x3, x4 = _tuple(p.question_template.split("=")[-1])
        assert len({x1, x2, x3, x4}) == 4
        assert Fraction(fold_dashes(p.answer)) == ((x1 - x3) * (x2 - x4)) / ((x2 - x3) * (x1 - x4))
        values.add(p.answer)
    assert len(values) >= 50


def test_64_12_conformal_classification_follows_a_transpose_a():
    lanes = Counter()
    for seed in range(300):
        p = _draw("64.12", "distance_euclidean", seed)
        a, b, c, d = _matrix_from(p.question_template)
        m00, m01, m11 = a * a + c * c, a * b + c * d, b * b + d * d
        if m01 == 0 and m00 == m11:
            expected = "Euclidean" if m00 == 1 else "similarity"
        else:
            expected = "affine"
        assert p.answer == expected, (seed, (a, b, c, d), p.answer)
        assert a * d - b * c != 0  # every drawn map is invertible
        lanes[expected] += 1
    assert set(lanes) == {"Euclidean", "similarity", "affine"}


def test_64_12_similarity_ratio_is_the_true_scale():
    ratios = set()
    for seed in range(300):
        p = _draw("64.12", "angle_similarity", seed)
        a, b, c, d = _matrix_from(p.question_template)
        k = int(fold_dashes(p.answer))
        assert a * a + c * c == k * k  # |A e1| = k
        assert b * b + d * d == k * k  # |A e2| = k
        assert a * b + c * d == 0  # columns stay orthogonal: angles preserved
        ratios.add(k)
    assert len(ratios) >= 5


def test_64_12_parallelism_gate_reads_the_bottom_row():
    for seed in range(300):
        p = _draw("64.12", "parallel_affine", seed)
        rows = re.findall(r"\[(-?\d+,-?\d+,-?\d+)\]", fold_dashes(p.question_template))
        bottom = [int(v) for v in rows[-1].split(",")]
        assert bottom[2] == 1
        assert p.answer == ("affine" if bottom[:2] == [0, 0] else "projective")


def test_64_12_mobius_image_and_area_scale_recompute():
    for seed in range(300):
        p = _draw("64.12", "general_circle_mobius", seed)
        text = fold_dashes(p.question_template)
        numerator_text, denominator_text = re.search(r"\(([^()]*)\)/\(([^()]*)\)", text).groups()
        a, b = _z_form(numerator_text)
        c, d = _z_form(denominator_text)
        x = int(re.search(r"(?:image of \$|to \$z=|m\()(-?\d+)", text).group(1))
        assert c != 0 and a * d - b * c != 0
        denominator = c * x + d
        expected = "∞" if denominator == 0 else str(Fraction(a * x + b, denominator))
        assert fold_dashes(p.answer) == expected

        p = _draw("64.12", "area_scale_affine", seed)
        a, b, c, d = _matrix_from(p.question_template)
        assert int(fold_dashes(p.answer)) == abs(a * d - b * c)


def _z_form(text: str) -> tuple[int, int]:
    """Parse `3z+2`, `−z`, `z−5`, `4` back into (coefficient, constant)."""
    text = fold_dashes(text)
    match = re.fullmatch(r"(-?\d*)z([+-]\d+)?", text)
    if match is None:
        return 0, int(text)
    head = match.group(1)
    coefficient = -1 if head == "-" else (1 if head == "" else int(head))
    return coefficient, int(match.group(2) or 0)
