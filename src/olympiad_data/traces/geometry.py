"""Lightweight verifier for canonical Stage 9-11 geometry traces."""

from __future__ import annotations

import math
import re
from dataclasses import dataclass
from fractions import Fraction
from typing import Callable, Iterable


GEOMETRY_DSL_PREFIXES = (
    "given:",
    "goal:",
    "use:",
    "fact:",
    "equation:",
    "substitute:",
    "solve:",
    "check:",
)

_REQUIRED_PROOF_PREFIXES = ("given:", "goal:", "use:")
_PROOF_STATE_ORDER = ("given:", "goal:", "use:", "fact:")
_THIN_SPACE = "\u202f"

SUPPORTED_GEOMETRY_THEOREM_KEYS = frozenset(
    {
        "angle_bisector_theorem",
        "angle_bisector_precondition",
        "area_form_ceva",
        "area_ratio_common_height",
        "AA_similarity_then_side_ratio",
        "auxiliary_construction_witness",
        "centroid_median_ratio",
        "ceva",
        "ceva_boundary_case",
        "ceva_precondition",
        "circle_standard_form",
        "coordinate_transform",
        # Notation-bridge rule keys (11.17-11.19). Before 2026-09-04 the three
        # generators put their registry names here.
        "cauchy_schwarz",
        "circle_equation",
        "complex_argument",
        "complex_conjugate",
        "complex_modulus",
        "determinant",
        "distance_formula",
        "dot_product",
        "interval_emptiness",
        "interval_membership",
        "locus_equation",
        "matrix_vector_product",
        "midpoint_formula",
        "parametric_line",
        "polar_conversion",
        "polar_form",
        "rectangular_form",
        "roots_of_unity",
        "rotation_by_i",
        "rotation_matrix",
        "set_builder",
        "set_membership",
        "vector_difference",
        "vector_norm",
        "vector_projection",
        "vector_translation",
        "zero_vector_test",
        "corresponding_angles",
        "cyclic_quadrilateral_precondition",
        "cyclic_opposite_angles",
        "equal_tangents_theorem",
        "equal_tangents_precondition",
        "equal_y_at_intersection",
        "equilateral_triangle_angles",
        "exterior_angle_theorem",
        "external_angle_arc_difference",
        "external_angle_bisector_theorem",
        "fortyfive_fortyfive_ninety_ratio",
        "heron_formula",
        "homothety_scale",
        "homothety_scale_composition",
        "inscribed_angle_theorem",
        "intersecting_chords_power",
        "inversion_power",
        "inversion_inside_outside_case",
        "isosceles_base_angles and triangle_angle_sum",
        "mass_points",
        "mass_points_balance",
        "mass_points_case_split",
        "mass_points_precondition",
        "median_length_precondition",
        "median_formula",
        "median_formula_rearranged",
        "median_precondition",
        "menelaus",
        "menelaus_boundary_case",
        "menelaus_extension_case",
        "menelaus_precondition",
        "parallel_line_similarity",
        "ptolemy",
        "ptolemy_square_case",
        "radical_axis_equal_power",
        "radius_to_tangent_congruence",
        "right_triangle_altitude_geometric_mean",
        "right_triangle_leg_projection",
        "same_side_interior_angles",
        "secant_tangent_power",
        "section_formula",
        "shoelace",
        "shoelace_precondition",
        "similar_triangle_precondition",
        "similar_triangle_side_ratio",
        "altitude_from_isosceles_median",
        "substitution_check",
        "substitute_line_into_circle",
        "tangent_chord_theorem",
        "theorem_recognition_table",
        "thirty_sixty_ninety_ratio",
        "triangle_angle_sum",
        "vertical_angles and corresponding_angles",
    }
)

SUPPORTED_GEOMETRY_THEOREM_KEYS = SUPPORTED_GEOMETRY_THEOREM_KEYS | frozenset(
    {
        "30-60-90 altitude construction",
        "alternate_exterior_angles",
        "alternate_interior_angles",
        "angle_bisector_converse",
        "area_base_height",
        "area_ratio_common_base",
        "area_ratio_common_height_converse_check",
        "area_ratio_common_height_precondition",
        "auxiliary_construction_precondition",
        "centroid_precondition",
        "ceva_rearranged",
        "circle_equation_substitution",
        "coincident_line_precondition",
        "converse_cyclic_quadrilateral",
        "coordinate_axis_intercept",
        "corresponding_angles_converse",
        "directed_ceva_case",
        "external_angle_precondition",
        "heron_formula_setup",
        "homothety_composition_precondition",
        "homothety_inverse",
        "homothety_precondition",
        "identity_homothety_case",
        "inscribed_angle_precondition",
        "intersecting_chords_precondition",
        "inversion_fixed_point",
        "inversion_precondition",
        "isosceles_angle_precondition",
        "isosceles_base_angle_precondition",
        "isosceles_base_angles",
        "line_circle_discriminant",
        "linear_pair and isosceles_base_angles",
        "mass_points_boundary_case",
        "mass_points_scale_invariance",
        "median_formula_precondition",
        "menelaus_directed_case",
        "menelaus_rearranged",
        "midline_similarity",
        "negative_homothety_scale",
        "origin_coordinate_case",
        "parallel_angle_precondition",
        "parallel_line_precondition",
        "perpendicular_coordinate_lines",
        "perpendicular_to_parallel_lines",
        "power_of_point_equal_secants",
        "power_of_point_secants",
        "ptolemy_precondition",
        "ptolemy_rearranged",
        "radical_axis_construction",
        "radical_axis_precondition",
        "right_triangle_altitude_precondition",
        "right_triangle_from_median",
        "same_arc_inscribed_angles",
        "same_side_interior_converse",
        "same_side_interior_precondition",
        "secant_tangent_precondition",
        "signed_shoelace",
        "special_right_triangle_precondition",
        "tangent_chord_precondition",
        "thirty_sixty_ninety_precondition",
        "triangle_angle_sum_precondition",
        "triangle_inequality_precondition",
        "two_secants_arc_difference",
        "1_rev=2π_rad",
        "arc_len_rad",
        "arccos_exact",
        "arcsin_exact",
        "inverse_unit_circle",
        "area_rad",
        "deg_to_rad",
        "deg_to_rad_before_sum",
        "directed_angle_mod",
        "directed_mod_2π",
        "k_mod_n",
        "law_cos",
        "law_cosines",
        "law_sin",
        "law_sines",
        "mod_2π",
        "mul_i_rot",
        "mul_neg_i_rot",
        "rad_formula_precondition",
        "rad_input_precondition",
        "rad_to_deg",
        "root_angle",
        "roots_of_unity",
        "unit_axis_values",
        "unit_circle",
        "unit_circle_exact",
        "unit_complex_rotation",
        "chord_length_rad",
        "sector_area_rad",
        "slope_tangent",
        "angle_between_lines",
        "right_triangle_exact",
        "nondegenerate_triangle_gate",
    }
)

_NUMERIC_CHECKERS: dict[str, Callable[["GeometryTrace"], tuple[tuple[str, ...], tuple[str, ...]]]] = {}

_THEOREM_PRECONDITIONS: dict[str, tuple[tuple[str, tuple[str, ...]], ...]] = {
    "angle_bisector_theorem": (("angle-bisector predicate", ("angle_bisector(",)),),
    "angle_bisector_precondition": (),
    "area_form_ceva": (("concurrency predicate", ("concurrent",)),),
    "area_ratio_common_height": (("common-height predicate", ("height",)),),
    "AA_similarity_then_side_ratio": (("angle-angle predicate", ("angle(A)=angle(D)", "angle(B)=angle(E)")),),
    "auxiliary_construction_witness": (("auxiliary witness", ("auxiliary(",)),),
    "centroid_median_ratio": (("centroid predicate", ("centroid(",)),),
    "ceva": (("concurrency predicate", ("concurrent",)),),
    "ceva_boundary_case": (("concurrency predicate", ("concurrent", "cevian")),),
    "ceva_precondition": (("cevian predicate", ("cevian",)),),
    "circle_standard_form": (("circle predicate", ("circle",)),),
    "coordinate_transform": (("point predicate", ("point(",)),),
    "corresponding_angles": (("parallel-line predicate", ("parallel(",)),),
    "cyclic_quadrilateral_precondition": (("opposite-angle data", ("angle",)),),
    "cyclic_opposite_angles": (("cyclic predicate", ("cyclic(",)),),
    "equal_tangents_theorem": (("tangent-from-point predicate", ("tangents_from_point(",)),),
    "equal_tangents_precondition": (("tangent/secant predicate", ("tangent",)),),
    "equal_y_at_intersection": (("two-line predicate", ("line(L1)", "line(L2)")),),
    "exterior_angle_theorem": (),
    "external_angle_arc_difference": (),
    "equilateral_triangle_angles": (("equilateral predicate", ("AB=BC=CA",)),),
    "external_angle_bisector_theorem": (("external-bisector predicate", ("external angle bisector",)),),
    "fortyfive_fortyfive_ninety_ratio": (("45-45-90 triangle predicate", ("45-45-90",)),),
    "heron_formula": (("triangle-side predicate", ("triangle_sides(",)),),
    "homothety_scale": (("homothety predicate", ("homothety",)),),
    "homothety_scale_composition": (("homothety predicate", ("homothet",)),),
    "inscribed_angle_theorem": (),
    "intersecting_chords_power": (("intersecting-chords predicate", ("chords_intersect",)),),
    "inversion_power": (),
    "inversion_inside_outside_case": (("inversion predicate", ("inversion",)),),
    "isosceles_base_angles and triangle_angle_sum": (("isosceles predicate", ("isosceles(",)),),
    "mass_points": (("cevian predicate", ("cevians(",)),),
    "mass_points_balance": (),
    "mass_points_case_split": (("mass assignment predicate", ("masses",)),),
    "mass_points_precondition": (("mass assignment predicate", ("mass",)),),
    "median_length_precondition": (("median predicate", ("median",)),),
    "median_formula": (("median triangle predicate", ("AB=AC",)),),
    "median_formula_rearranged": (("median triangle predicate", ("median",)),),
    "median_precondition": (("median predicate", ("median",)),),
    "menelaus": (("collinearity predicate", ("collinear",)),),
    "menelaus_boundary_case": (("Menelaus setup predicate", ("Menelaus",)),),
    "menelaus_extension_case": (("transversal predicate", ("transversal",)),),
    "menelaus_precondition": (("Menelaus setup predicate", ("given:",)),),
    "parallel_line_similarity": (("parallel construction predicate", ("DE∥BC",)),),
    "ptolemy": (("cyclic predicate", ("cyclic",)),),
    "ptolemy_square_case": (("cyclic predicate", ("square", "cyclic")),),
    "radical_axis_equal_power": (),
    "radius_to_tangent_congruence": (("two-tangent predicate", ("tangent(PA)", "tangent(PB)")),),
    "right_triangle_altitude_geometric_mean": (("right-triangle altitude predicate", ("right_triangle_altitude",)),),
    "right_triangle_leg_projection": (("right-triangle altitude predicate", ("right_triangle_altitude",)),),
    "same_side_interior_angles": (("parallel-line predicate", ("parallel(",)),),
    "secant_tangent_power": (("tangent/secant predicate", ("tangent_secant",)),),
    "section_formula": (("internal-section predicate", ("divides AB internally",)),),
    "shoelace": (("vertex predicate", ("vertices",)),),
    "shoelace_precondition": (("vertex predicate", ("vertices", "triangle")),),
    "similar_triangle_precondition": (("similarity ratio data", ("AB/DE", "BC/EF")),),
    "similar_triangle_side_ratio": (("similarity predicate", ("similar(",)),),
    "altitude_from_isosceles_median": (("isosceles midpoint predicate", ("AB=AC", "midpoint")),),
    "substitute_line_into_circle": (("circle-line predicate", ("circle(", "line(")),),
    "substitution_check": (("coordinate predicate", ("coordinate", "point")),),
    "tangent_chord_theorem": (("tangent-chord predicate", ("tangent", "chord")),),
    "theorem_recognition_table": (("recognition signal", ("recognition_signal(",)),),
    "thirty_sixty_ninety_ratio": (),
    "triangle_angle_sum": (("triangle angle data", ("angle",)),),
    "vertical_angles and corresponding_angles": (("parallel and vertical predicate", ("parallel(", "vertical(")),),
}


@dataclass(frozen=True, slots=True)
class GeometryTrace:
    """Parsed view of a canonical geometry trace."""

    lines: tuple[str, ...]
    by_prefix: dict[str, tuple[str, ...]]
    theorem_key: str | None


@dataclass(frozen=True, slots=True)
class GeometryTraceValidationReport:
    """Structured result for geometry trace validation."""

    valid: bool
    errors: tuple[str, ...]
    warnings: tuple[str, ...]
    checked_steps: int
    theorem_key: str | None = None
    solver_results: tuple = ()
    mode: str = "geometry"

    @property
    def strategy_key(self) -> str | None:
        """Compatibility alias used by shared proof-graph certification."""

        return self.theorem_key

    def raise_for_errors(self) -> None:
        if not self.valid:
            raise ValueError("; ".join(self.errors))


def verify_geometry_trace(steps: Iterable[object]) -> GeometryTraceValidationReport:
    """Validate the first bounded slice of the Stage 9-11 geometry DSL.

    This verifier intentionally does not attempt full theorem proving. It checks
    the canonical proof-state surface and recomputes a small set of numeric
    invariants used by the current generators.
    """

    lines = tuple(_step_content(step).strip() for step in steps)
    errors: list[str] = []
    warnings: list[str] = []

    if not lines:
        return GeometryTraceValidationReport(
            valid=False,
            errors=("trace must contain at least one step",),
            warnings=(),
            checked_steps=0,
            theorem_key=None,
        )

    by_prefix: dict[str, list[str]] = {prefix: [] for prefix in GEOMETRY_DSL_PREFIXES}
    seen_prefixes: list[tuple[int, str]] = []

    for index, line in enumerate(lines):
        if not line:
            errors.append(f"step {index}: content cannot be empty")
            continue
        if "{{" in line or "}}" in line:
            errors.append(f"step {index}: unresolved trace slot marker in {line!r}")

        prefix = _line_prefix(line)
        if prefix is not None:
            by_prefix[prefix].append(line)
            if prefix in _PROOF_STATE_ORDER:
                seen_prefixes.append((index, prefix))
            continue

        starts_math = line.startswith("$")
        ends_math = line.endswith("$")
        if starts_math != ends_math:
            errors.append(f"step {index}: malformed LaTeX equation wrapper {line!r}")
        elif not starts_math:
            errors.append(
                f"step {index}: non-DSL equation step must be wrapped in $...$: {line!r}"
            )

    for prefix in _REQUIRED_PROOF_PREFIXES:
        if not by_prefix[prefix]:
            errors.append(f"trace must include a {prefix} step")

    errors.extend(_check_proof_state_order(seen_prefixes))

    theorem_key = _extract_theorem_key(tuple(by_prefix["use:"]))
    if theorem_key is None:
        if by_prefix["use:"]:
            errors.append("use step must name a theorem key")
    elif theorem_key not in SUPPORTED_GEOMETRY_THEOREM_KEYS:
        errors.append(f"unsupported geometry theorem key {theorem_key!r}")

    trace = GeometryTrace(
        lines=lines,
        by_prefix={prefix: tuple(values) for prefix, values in by_prefix.items()},
        theorem_key=theorem_key,
    )

    if theorem_key in _NUMERIC_CHECKERS:
        theorem_errors, theorem_warnings = _NUMERIC_CHECKERS[theorem_key](trace)
        errors.extend(theorem_errors)
        warnings.extend(theorem_warnings)
    elif theorem_key in SUPPORTED_GEOMETRY_THEOREM_KEYS:
        warnings.append(f"{theorem_key}: structural validation only")

    errors.extend(_check_theorem_preconditions(trace))

    return GeometryTraceValidationReport(
        valid=not errors,
        errors=tuple(errors),
        warnings=tuple(warnings),
        checked_steps=len(lines),
        theorem_key=theorem_key,
    )


def _step_content(step: object) -> str:
    if isinstance(step, str):
        return step
    content = getattr(step, "content", None)
    if isinstance(content, str):
        return content
    raise TypeError(f"geometry trace step must be a string or expose .content, got {type(step)!r}")


def _line_prefix(line: str) -> str | None:
    return next((prefix for prefix in GEOMETRY_DSL_PREFIXES if line.startswith(prefix)), None)


def _check_proof_state_order(seen_prefixes: list[tuple[int, str]]) -> tuple[str, ...]:
    errors: list[str] = []
    max_rank = -1
    for index, prefix in seen_prefixes:
        rank = _PROOF_STATE_ORDER.index(prefix)
        if rank < max_rank:
            expected = _PROOF_STATE_ORDER[max_rank]
            errors.append(
                f"step {index}: {prefix} appears after {expected}; expected proof-state order "
                "given -> goal -> use -> fact"
            )
        else:
            max_rank = rank
    return tuple(errors)


def _extract_theorem_key(use_lines: tuple[str, ...]) -> str | None:
    if not use_lines:
        return None
    use_payload = use_lines[0].removeprefix("use:").strip()
    if not use_payload:
        return None
    return use_payload.split("(", 1)[0].strip()


def _first_use_index(trace: GeometryTrace) -> int | None:
    return next(
        (index for index, line in enumerate(trace.lines) if line.startswith("use:")),
        None,
    )


def _check_theorem_preconditions(trace: GeometryTrace) -> tuple[str, ...]:
    if trace.theorem_key is None:
        return ()
    requirements = _THEOREM_PRECONDITIONS.get(trace.theorem_key, ())
    if not requirements:
        return ()

    use_index = _first_use_index(trace)
    if use_index is None:
        return ()
    pre_use_surface = "\n".join(trace.lines[:use_index])
    errors: list[str] = []
    for label, required_fragments in requirements:
        if not all(fragment in pre_use_surface for fragment in required_fragments):
            fragment_text = ", ".join(required_fragments)
            errors.append(
                f"{trace.theorem_key}: missing {label} before use step; "
                f"expected {fragment_text}"
            )
    return tuple(errors)


def _math_lines(trace: GeometryTrace) -> tuple[str, ...]:
    return tuple(_unwrap_math(line) for line in trace.lines if _line_prefix(line) is None)


def _unwrap_math(line: str) -> str:
    return line[1:-1] if line.startswith("$") and line.endswith("$") else line


def _parse_int(text: str) -> int:
    normalized = (
        text.replace(",", "")
        .replace(_THIN_SPACE, "")
        .replace("−", "-")
        .replace("°", "")
        .strip()
    )
    return int(normalized)


def _parse_fraction(text: str) -> Fraction:
    normalized = text.replace(",", "").replace(_THIN_SPACE, "").replace("−", "-").strip()
    return Fraction(normalized)


def _last_degree(line: str) -> int | None:
    matches = re.findall(r"([−-]?\d[\d,]*)°", line)
    if not matches:
        return None
    return _parse_int(matches[-1])


def _last_pi_multiple(line: str) -> Fraction | None:
    """Return the last exact rational multiple of pi in an equality line."""
    matches = re.findall(r"(?:^|=)([−-]?(?:\d+)?π(?:/\d+)?)", _unwrap_math(line))
    if not matches:
        return None
    text = matches[-1].replace("−", "-")
    numerator_text, _, denominator_text = text.partition("/")
    coefficient = numerator_text.removesuffix("π")
    if coefficient in {"", "+"}:
        numerator = 1
    elif coefficient == "-":
        numerator = -1
    else:
        numerator = int(coefficient)
    denominator = int(denominator_text) if denominator_text else 1
    return Fraction(numerator, denominator)


def _result_line(trace: GeometryTrace) -> str | None:
    math_lines = _math_lines(trace)
    return math_lines[-1] if math_lines else None


def _check_triangle_angle_sum(trace: GeometryTrace) -> tuple[tuple[str, ...], tuple[str, ...]]:
    errors: list[str] = []
    given = trace.by_prefix["given:"][0] if trace.by_prefix["given:"] else ""
    match = re.search(r"angle\(A\)=([−-]?\d[\d,]*)°, angle\(B\)=([−-]?\d[\d,]*)°", given)
    if match is None:
        match = re.search(r"angles\(A=([−-]?\d[\d,]*)°,B=([−-]?\d[\d,]*)°\)", given)
    result = _result_line(trace)
    c = _last_degree(result or "")
    if match is None or c is None:
        return (), ("triangle_angle_sum: structural validation only for non-canonical angle trace",)
    a = _parse_int(match.group(1))
    b = _parse_int(match.group(2))
    if a <= 0 or b <= 0 or c <= 0:
        errors.append(
            f"triangle_angle_sum: nondegenerate triangle requires positive angles, got {a}, {b}, {c}"
        )
    if a + b >= 180:
        errors.append(
            f"triangle_angle_sum: nondegenerate triangle requires A+B<180°, got {a + b}°"
        )
    if a + b + c != 180:
        errors.append(f"triangle_angle_sum: expected A+B+C=180°, got {a}+{b}+{c}")
    return tuple(errors), ()


def _check_exterior_angle(trace: GeometryTrace) -> tuple[tuple[str, ...], tuple[str, ...]]:
    errors: list[str] = []
    given = trace.by_prefix["given:"][0] if trace.by_prefix["given:"] else ""
    match = re.search(r"remote_angles\(A=([−-]?\d[\d,]*)°,B=([−-]?\d[\d,]*)°\)", given)
    result = _last_degree(_result_line(trace) or "")
    if match is None or result is None:
        exterior_match = re.search(
            r"exterior_angle\(C\)=([−-]?\d[\d,]*)°, remote_angle\(A\)=([−-]?\d[\d,]*)°",
            given,
        )
        if exterior_match is None or result is None:
            return (), ("exterior_angle_theorem: structural validation only for non-canonical angle trace",)
        exterior = _parse_int(exterior_match.group(1))
        a = _parse_int(exterior_match.group(2))
        if result != exterior - a:
            errors.append(
                f"exterior_angle_theorem: expected missing remote angle {exterior - a}°, got {result}°"
            )
        return tuple(errors), ()
    a = _parse_int(match.group(1))
    b = _parse_int(match.group(2))
    if a <= 0 or b <= 0 or a + b >= 180:
        errors.append(
            "exterior_angle_theorem: directed exterior-angle precondition requires "
            f"positive remote angles with sum < 180°, got {a}° and {b}°"
        )
    if result != a + b:
        errors.append(f"exterior_angle_theorem: expected exterior angle {a + b}°, got {result}°")
    return tuple(errors), ()


def _check_inscribed_angle(trace: GeometryTrace) -> tuple[tuple[str, ...], tuple[str, ...]]:
    errors: list[str] = []
    given = trace.by_prefix["given:"][0] if trace.by_prefix["given:"] else ""
    result = _last_degree(_result_line(trace) or "")
    if result is None:
        result_pi = _last_pi_multiple(_result_line(trace) or "")
        arc_pi_match = re.search(
            r"(?:arc_AC|near_semicircle_arc)=([−-]?(?:\d+)?π(?:/\d+)?)",
            given,
        )
        if result_pi is None or arc_pi_match is None:
            return (("inscribed_angle_theorem: could not parse result angle",), ())
        arc_pi = _last_pi_multiple("=" + arc_pi_match.group(1))
        if arc_pi is None:
            return (("inscribed_angle_theorem: could not parse intercepted arc",), ())
        if not Fraction(0) < arc_pi < Fraction(2):
            errors.append(
                "inscribed_angle_theorem: intercepted arc must be between 0 and 2π, "
                f"got {arc_pi}π"
            )
        if result_pi != arc_pi / 2:
            errors.append(
                "inscribed_angle_theorem: expected exact half-arc angle "
                f"{arc_pi / 2}π, got {result_pi}π"
            )
        return tuple(errors), ()

    arc_match = re.search(r"(?:^|[\s,])arc_AC=([−-]?\d[\d,]*)°", given)
    if arc_match is None:
        arc_match = re.search(r"arc=([−-]?\d[\d,]*)°", given)
    if arc_match is not None:
        arc = _parse_int(arc_match.group(1))
        if not 0 < arc < 360:
            errors.append(f"inscribed_angle_theorem: intercepted arc must be between 0° and 360°, got {arc}°")
        if not 0 < result < 180:
            errors.append(f"inscribed_angle_theorem: inscribed angle must be between 0° and 180°, got {result}°")
        if result * 2 != arc:
            errors.append(f"inscribed_angle_theorem: expected angle {arc / 2:g}°, got {result}°")
        return tuple(errors), ()

    angle_match = re.search(r"angle\(ABC\)=([−-]?\d[\d,]*)°", given)
    if angle_match is not None:
        angle = _parse_int(angle_match.group(1))
        if not 0 < angle < 180:
            errors.append(f"inscribed_angle_theorem: inscribed angle must be between 0° and 180°, got {angle}°")
        if not 0 < result < 360:
            errors.append(f"inscribed_angle_theorem: intercepted arc must be between 0° and 360°, got {result}°")
        if result != angle * 2:
            errors.append(f"inscribed_angle_theorem: expected arc {angle * 2}°, got {result}°")
        return tuple(errors), ()

    minor_match = re.search(r"minor_arc_AC=([−-]?\d[\d,]*)°", given)
    if minor_match is not None and "major_arc" in (result_line := (_result_line(trace) or "")):
        minor = _parse_int(minor_match.group(1))
        if not 0 < minor < 360:
            errors.append(f"inscribed_angle_theorem: minor arc must be between 0° and 360°, got {minor}°")
        if result != 360 - minor:
            errors.append(f"inscribed_angle_theorem: expected major arc {360 - minor}°, got {result}°")
        return tuple(errors), ()

    return (), ("inscribed_angle_theorem: structural validation only for non-canonical circle-angle trace",)


def _check_angle_bisector(trace: GeometryTrace) -> tuple[tuple[str, ...], tuple[str, ...]]:
    errors: list[str] = []
    math_lines = _math_lines(trace)
    bd_line = next((line for line in math_lines if line.startswith("BD=")), None)
    dc_line = next((line for line in math_lines if line.startswith("DC=")), None)
    if not (
        bd_line is not None
        and dc_line is not None
        and "·" in bd_line
        and "·" in dc_line
        and "/(" in bd_line
        and "/(" in dc_line
    ):
        return (), ("angle_bisector_theorem: structural validation only for non-side-split trace",)
    bd = _parse_bisector_line(bd_line, "BD")
    dc = _parse_bisector_line(dc_line, "DC")
    if bd is None or dc is None:
        return (), ("angle_bisector_theorem: structural validation only for non-canonical split trace",)

    bc_bd, bd_multiplier, bd_den_left, bd_den_right, bd_value = bd
    bc_dc, dc_multiplier, dc_den_left, dc_den_right, dc_value = dc
    if (
        bc_bd != bc_dc
        or bd_multiplier != bd_den_left
        or dc_multiplier != dc_den_right
        or bd_den_left != dc_den_left
        or bd_den_right != dc_den_right
    ):
        errors.append("angle_bisector_theorem: BD and DC equations use inconsistent AB/AC/BC values")
    ab = bd_den_left
    ac = bd_den_right
    warnings: list[str] = []
    if ab <= 0 or ac <= 0 or bc_bd <= 0:
        errors.append(
            "angle_bisector_theorem: nondegenerate triangle requires positive side lengths "
            "for AB, AC, and BC"
        )
    if ab + ac <= bc_bd:
        warnings.append(
            "angle_bisector_theorem: structural side split accepted, but AB+AC<=BC "
            "so this trace does not witness a nondegenerate triangle"
        )
    if bd_value + dc_value != bc_bd:
        errors.append(
            f"angle_bisector_theorem: expected BD+DC={bc_bd}, got {bd_value + dc_value}"
        )
    if bd_value * ac != dc_value * ab:
        errors.append("angle_bisector_theorem: BD/DC does not match AB/AC")
    if bd_value != Fraction(bc_bd * ab, ab + ac):
        errors.append(f"angle_bisector_theorem: BD value {bd_value} is not BC*AB/(AB+AC)")
    if dc_value != Fraction(bc_bd * ac, ab + ac):
        errors.append(f"angle_bisector_theorem: DC value {dc_value} is not BC*AC/(AB+AC)")
    return tuple(errors), tuple(warnings)


def _parse_bisector_line(line: str | None, segment: str) -> tuple[int, int, int, int, Fraction] | None:
    if line is None:
        return None
    pattern = rf"{segment}=([−-]?\d[\d,]*)·([−-]?\d[\d,]*)/\(([−-]?\d[\d,]*)\+([−-]?\d[\d,]*)\)=([−-]?\d[\d,]*(?:/\d[\d,]*)?)$"
    match = re.fullmatch(pattern, line)
    if match is None:
        return None
    return (
        _parse_int(match.group(1)),
        _parse_int(match.group(2)),
        _parse_int(match.group(3)),
        _parse_int(match.group(4)),
        _parse_fraction(match.group(5)),
    )


def _check_external_angle_arc_difference(
    trace: GeometryTrace,
) -> tuple[tuple[str, ...], tuple[str, ...]]:
    errors: list[str] = []
    substitute = next(
        (
            line
            for line in _math_lines(trace)
            if "−" in line and "/2" in line and "°" in line
        ),
        "",
    )
    match = re.search(r"\(([−-]?\d[\d,]*)°−([−-]?\d[\d,]*)°\)/2", substitute)
    result = _last_degree(_result_line(trace) or "")
    if match is None or result is None:
        return (), ("external_angle_arc_difference: structural validation only for non-canonical arc trace",)
    far_arc = _parse_int(match.group(1))
    near_arc = _parse_int(match.group(2))
    if not 0 < near_arc < far_arc < 360:
        errors.append(
            "external_angle_arc_difference: directed arc precondition requires "
            f"0° < near_arc < far_arc < 360°, got {near_arc}° and {far_arc}°"
        )
    expected = Fraction(far_arc - near_arc, 2)
    if Fraction(result) != expected:
        errors.append(
            f"external_angle_arc_difference: expected {(far_arc - near_arc)}/2={expected}°, got {result}°"
        )
    return tuple(errors), ()


def _check_line_circle(trace: GeometryTrace) -> tuple[tuple[str, ...], tuple[str, ...]]:
    errors: list[str] = []
    math_lines = _math_lines(trace)
    substitute = next((line for line in math_lines if line.startswith("x²+")), "")
    solve = next((line for line in math_lines if line.startswith("x²=")), "")
    result = _result_line(trace) or ""

    setup = re.fullmatch(r"x²\+([−-]?\d[\d,]*)²=([−-]?\d[\d,]*)²", substitute)
    solved = re.fullmatch(r"x²=([−-]?\d[\d,]*)", solve)
    points = re.fullmatch(
        r"\(x,y\)=\(([−-]?\d[\d,]*), ([−-]?\d[\d,]*)\), \(([−-]?\d[\d,]*), ([−-]?\d[\d,]*)\)",
        result,
    )
    if setup is None or solved is None or points is None:
        return (), ("substitute_line_into_circle: structural validation only for non-canonical line-circle trace",)

    y = _parse_int(setup.group(1))
    radius = _parse_int(setup.group(2))
    x_squared = _parse_int(solved.group(1))
    if radius <= 0:
        errors.append(f"substitute_line_into_circle: circle radius must be positive, got {radius}")
    if abs(y) >= radius:
        errors.append(
            "substitute_line_into_circle: secant line must meet the circle in two distinct points, "
            f"got |y|={abs(y)} and radius={radius}"
        )
    expected_x_squared = radius * radius - y * y
    if x_squared != expected_x_squared:
        errors.append(
            f"substitute_line_into_circle: expected x²={expected_x_squared}, got {x_squared}"
        )
        return tuple(errors), ()

    x = math.isqrt(x_squared)
    if x * x != x_squared:
        errors.append(f"substitute_line_into_circle: x²={x_squared} is not an exact square")
        return tuple(errors), ()

    left_x, left_y, right_x, right_y = (_parse_int(group) for group in points.groups())
    if (left_x, left_y, right_x, right_y) != (-x, y, x, y):
        errors.append(
            "substitute_line_into_circle: result points do not match "
            f"({-x}, {y}), ({x}, {y})"
        )
    return tuple(errors), ()


def _check_heron_structural(trace: GeometryTrace) -> tuple[tuple[str, ...], tuple[str, ...]]:
    math_lines = _math_lines(trace)
    errors: list[str] = []
    if not any(line.startswith("s=(") for line in math_lines):
        warnings = ("heron_formula: structural validation only; exact radical area is not recomputed",)
        return (), warnings
    else:
        semiperimeter = next(line for line in math_lines if line.startswith("s=("))
        match = re.fullmatch(
            r"s=\(([−-]?\d[\d,]*)\+([−-]?\d[\d,]*)\+([−-]?\d[\d,]*)\)/2=.*",
            semiperimeter,
        )
        if match is None:
            errors.append("heron_formula: could not parse side lengths from semiperimeter step")
        else:
            a, b, c = (_parse_int(group) for group in match.groups())
            if a <= 0 or b <= 0 or c <= 0 or a + b <= c or a + c <= b or b + c <= a:
                errors.append(
                    "heron_formula: nondegenerate triangle requires positive side lengths "
                    "satisfying triangle inequalities"
                )
    warnings = ("heron_formula: structural validation only; exact radical area is not recomputed",)
    return tuple(errors), warnings


def _check_auxiliary_construction(trace: GeometryTrace) -> tuple[tuple[str, ...], tuple[str, ...]]:
    errors: list[str] = []
    if not any(line.startswith("fact: constructed(") for line in trace.lines):
        errors.append("auxiliary_construction_witness: missing concrete construction witness")
    if not any(line.startswith("check: witness_") for line in trace.lines):
        errors.append("auxiliary_construction_witness: missing witness check step")
    return tuple(errors), ()


_NUMERIC_CHECKERS.update(
    {
        "angle_bisector_theorem": _check_angle_bisector,
        "auxiliary_construction_witness": _check_auxiliary_construction,
        "exterior_angle_theorem": _check_exterior_angle,
        "external_angle_arc_difference": _check_external_angle_arc_difference,
        "heron_formula": _check_heron_structural,
        "inscribed_angle_theorem": _check_inscribed_angle,
        "substitute_line_into_circle": _check_line_circle,
        "triangle_angle_sum": _check_triangle_angle_sum,
    }
)


# Euclidea-inspired sibling stages (GEOMETRY-VARIANTS-1, bands 9-11): their
# theorem keys and numeric checkers live in `geometry_euclidea` so this file
# only learns the names. Imported last because it reads nothing from here.
from olympiad_data.traces.geometry_euclidea import EUCLIDEA_CHECKERS as _EUCLIDEA_CHECKERS  # noqa: E402

SUPPORTED_GEOMETRY_THEOREM_KEYS = SUPPORTED_GEOMETRY_THEOREM_KEYS | frozenset(_EUCLIDEA_CHECKERS)
_NUMERIC_CHECKERS.update(_EUCLIDEA_CHECKERS)
