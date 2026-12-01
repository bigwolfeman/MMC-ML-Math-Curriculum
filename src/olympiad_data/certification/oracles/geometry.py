"""Exact geometry certification oracles.

These checks only promote traces when the oracle can recompute the local
geometry fact from trace literals. Structural theorem-use markers are left at
the strategy-validator layer.
"""

from __future__ import annotations

import math
import re
from fractions import Fraction

from olympiad_data.certification.levels import CertificationLevel
from olympiad_data.certification.oracles import (
    OracleCertification,
    refuted_check,
    unknown_check,
    verified_check,
)
from olympiad_data.generators.base import Problem
from olympiad_data.traces.strategy import StrategyTraceValidationReport


def certify(
    problem: Problem,
    trace_report: StrategyTraceValidationReport,
) -> OracleCertification:
    """Certify exact geometry leaves that can be independently recomputed."""

    if not trace_report.valid:
        return OracleCertification()

    lines = _lines(problem)
    checks = []

    distance = _coordinate_distance_check(problem, lines)
    if distance is not None:
        checks.append(distance)

    second_distance = _second_distance_check(problem, lines)
    if second_distance is not None:
        checks.append(second_distance)

    triangle_area = _triangle_area_check(problem, lines)
    if triangle_area is not None:
        checks.append(triangle_area)

    inversion = _inversion_formula_check(problem, lines)
    if inversion is not None:
        checks.append(inversion)

    for checker in (
        _directed_angle_check,
        _cyclic_angle_relation_check,
        _cyclic_predicate_check,
        _tangent_parallel_check,
        _auxiliary_construction_check,
        _miquel_check,
        _spiral_similarity_check,
        _simson_coordinate_check,
        _euler_ninepoint_check,
        _incenter_excenter_check,
        _homothety_scale_check,
        _barycentric_mass_check,
        _complex_plane_check,
    ):
        result = checker(problem, lines)
        if result is not None:
            checks.append(result)

    if not checks and _expects_coordinate_oracle(lines):
        checks.append(
            unknown_check(
                id="geometry_coordinate_distance",
                backend="python_exact",
                kind="exact_geometry_leaf",
                message="geometry_coordinate_validator marker was present but no parseable exact coordinate leaf was found",
            )
        )

    achieved = (
        CertificationLevel.C2_PROOF_LEAF
        if checks and all(check.status.value == "verified" for check in checks)
        else None
    )
    return OracleCertification(checks=tuple(checks), achieved_level=achieved)


def _lines(problem: Problem) -> tuple[str, ...]:
    return tuple(step.content.strip() for step in problem.steps)


def _leading_leaf_id(line: str) -> str | None:
    match = re.match(r"(?:claim|lemma):\s+([A-Z][A-Za-z0-9_]*)\b", line)
    return match.group(1) if match is not None else None


def _coordinate_distance_leaf_id(lines: tuple[str, ...], claim: str) -> str | None:
    for line in lines:
        if not line.startswith("lemma:"):
            continue
        if "AB^2" in line or "distance" in line or "squared-distance" in line:
            return _leading_leaf_id(line)
    claimed = _leading_leaf_id(claim)
    if claimed is not None and not re.fullmatch(r"P\d+", claimed):
        return claimed
    return None


def _matching_lemma_leaf(
    lines: tuple[str, ...],
    keywords: tuple[str, ...],
) -> str | None:
    for line in lines:
        lowered = line.lower()
        if not line.startswith("lemma:") or not all(
            keyword.lower() in lowered for keyword in keywords
        ):
            continue
        return _leading_leaf_id(line)
    return None


def _certified_leaf_details(leaf_id: str | None) -> tuple[str, ...]:
    return (f"certifies_leaf={leaf_id}",) if leaf_id is not None else ()


def _normalize_number(text: str) -> str:
    return text.replace(",", "").replace("−", "-").replace("°", "").strip()


def _parse_int(text: str) -> int:
    return int(_normalize_number(text))


def _fmt_int(value: int) -> str:
    if value < 0:
        return f"−{abs(value):,}"
    return f"{value:,}"


def _parse_fraction(text: str) -> Fraction:
    return Fraction(_normalize_number(text))


def _answer_fraction(problem: Problem) -> Fraction | None:
    try:
        return _parse_fraction(problem.answer)
    except ValueError:
        return None


def _expects_coordinate_oracle(lines: tuple[str, ...]) -> bool:
    return any(line == "verified_by: geometry_coordinate_validator" for line in lines)


def _answer_text(problem: Problem) -> str:
    return problem.answer.replace("−", "-").replace("°", "").strip()


def _degree_fraction(text: str) -> Fraction:
    return _parse_fraction(text)


def _contains_final(lines: tuple[str, ...], target: str) -> bool:
    return any(line == f"check: final {target}" for line in lines)


def _line_contains(lines: tuple[str, ...], prefix: str, needle: str) -> bool:
    return any(line.startswith(prefix) and needle in line for line in lines)


def _geometry_verified(id: str, kind: str, message: str, details: tuple[str, ...] = ()):
    return verified_check(id=id, backend="python_exact", kind=kind, message=message, details=details)


def _geometry_refuted(id: str, kind: str, message: str, errors: list[str]):
    return refuted_check(
        id=id,
        backend="python_exact",
        kind=kind,
        message=message,
        details=tuple(errors),
    )


def _cyclic_angle_relation_check(problem: Problem, lines: tuple[str, ...]):
    marker_seen = any(
        "cyclic_opposite_angles" in line or "cyclic opposite-angle" in line
        for line in lines
    )
    if not marker_seen:
        return None

    given = next(
        (
            line
            for line in lines
            if line.startswith("given:")
            and "ABCD cyclic" in line
            and "angle_A=" in line
        ),
        None,
    )
    derive = next(
        (
            line
            for line in lines
            if line.startswith("derive_property:")
            and "cyclic_opposite_angles" in line
            and "angle_A+angle_C=" in line
        ),
        None,
    )
    final = next(
        (
            line
            for line in lines
            if line == "check: final cyclic_opposite_angles=180"
        ),
        None,
    )
    if given is None or derive is None or final is None:
        return unknown_check(
            id="geometry_cyclic_angle_relation",
            backend="python_exact",
            kind="cyclic_opposite_angle_sum",
            message="could not parse complete cyclic opposite-angle relation leaf",
        )

    angle_a_match = re.search(r"angle_A=([−-]?\d[\d,]*)", given)
    derive_match = re.search(
        r"angle_A\+angle_C=([−-]?\d[\d,]*)\+([−-]?\d[\d,]*)=([−-]?\d[\d,]*)",
        derive,
    )
    if angle_a_match is None or derive_match is None:
        return unknown_check(
            id="geometry_cyclic_angle_relation",
            backend="python_exact",
            kind="cyclic_opposite_angle_sum",
            message="could not parse cyclic opposite-angle operands",
        )

    angle_a = _parse_int(angle_a_match.group(1))
    # angle_C may be stated in the given line (legacy multi-lemma assemblies) or
    # left for the oracle to recompute as the cyclic supplement 180-angle_A. The
    # honest single-leaf form (stage 19.9) does NOT pre-state angle_C in the
    # given (that would leak the answer); the oracle derives it here so the
    # opposite-angle relation is verified from angle_A alone.
    angle_c_match = re.search(r"angle_C=([−-]?\d[\d,]*)", given)
    angle_c = _parse_int(angle_c_match.group(1)) if angle_c_match else 180 - angle_a
    da, dc, total = (_parse_int(derive_match.group(i)) for i in (1, 2, 3))
    errors: list[str] = []
    if angle_a <= 0 or angle_c <= 0:
        errors.append(f"angles must be positive, got angle_A={angle_a}, angle_C={angle_c}")
    if angle_a >= 180 or angle_c >= 180:
        errors.append(f"angles must be below 180°, got angle_A={angle_a}, angle_C={angle_c}")
    if (da, dc) != (angle_a, angle_c):
        errors.append(f"derive operands {(da, dc)} do not match givens {(angle_a, angle_c)}")
    if total != angle_a + angle_c:
        errors.append(f"derive total {total} does not equal {angle_a}+{angle_c}")
    if total != 180:
        errors.append(f"opposite angle sum is {total}, expected 180")
    # Accept either the legacy assembly answer ("proof assembled") or the honest
    # computed opposite angle (stage 19.9 reports angle_C = 180 - angle_A).
    if _answer_text(problem) not in {"proof assembled", "assembled", str(angle_c), f"{angle_c:,}"}:
        errors.append(
            f"answer={problem.answer!r}, expected proof assembled, assembled, or {angle_c}"
        )
    if errors:
        return _geometry_refuted(
            "geometry_cyclic_angle_relation",
            "cyclic_opposite_angle_sum",
            "cyclic opposite-angle relation failed exact recomputation",
            errors,
        )
    return _geometry_verified(
        "geometry_cyclic_angle_relation",
        "cyclic_opposite_angle_sum",
        f"verified cyclic opposite angles {angle_a}+{angle_c}=180",
        details=_certified_leaf_details(
            _matching_lemma_leaf(lines, ("cyclic", "angle"))
            or _matching_lemma_leaf(lines, ("opposite-angle",))
        ),
    )


def _directed_angle_check(problem: Problem, lines: tuple[str, ...]):
    given = next((line for line in lines if line.startswith("given: angle(l,m)=") and "angle(n,p)=" in line), None)
    derive = next((line for line in lines if line.startswith("derive_property: equation=x=(") and "mod 180" in line), None)
    final = next((line for line in lines if line.startswith("check: final directed_angle(x)=")), None)
    if given is None and derive is None and final is None:
        return None
    if given is None or derive is None or final is None:
        return unknown_check(
            id="geometry_directed_angle",
            backend="python_exact",
            kind="directed_angle_mod_180",
            message="could not parse complete directed-angle arithmetic leaf",
        )

    given_match = re.search(r"angle\(l,m\)=([−-]?\d[\d,]*)°, angle\(n,p\)=([−-]?\d[\d,]*)°", given)
    derive_match = re.search(r"x=\(([−-]?\d[\d,]*)°([+-])([−-]?\d[\d,]*)°\) mod 180", derive)
    final_match = re.search(r"directed_angle\(x\)=([−-]?\d[\d,]*)°", final)
    if given_match is None or derive_match is None or final_match is None:
        return unknown_check(
            id="geometry_directed_angle",
            backend="python_exact",
            kind="directed_angle_mod_180",
            message="could not parse directed-angle operands",
        )

    a = _parse_int(given_match.group(1))
    b = _parse_int(given_match.group(2))
    da = _parse_int(derive_match.group(1))
    db = _parse_int(derive_match.group(3))
    op = derive_match.group(2)
    expected = (a + b if op == "+" else a - b) % 180
    reported = _parse_int(final_match.group(1))
    answer = _answer_fraction(problem)
    errors: list[str] = []
    if (da, db) != (a, b):
        errors.append(f"derive operands {(da, db)} do not match givens {(a, b)}")
    if reported != expected:
        errors.append(f"directed angle reports {reported}, expected {expected}")
    if answer != Fraction(expected):
        errors.append(f"answer={problem.answer!r}, expected {expected}°")
    if errors:
        return _geometry_refuted(
            "geometry_directed_angle",
            "directed_angle_mod_180",
            "directed-angle arithmetic failed exact recomputation",
            errors,
        )
    return _geometry_verified(
        "geometry_directed_angle",
        "directed_angle_mod_180",
        f"recomputed directed angle ({a}{op}{b}) mod 180 = {expected}",
    )


def _cyclic_predicate_check(problem: Problem, lines: tuple[str, ...]):
    if not any("goal: cyclic(A,B,C,D)" in line for line in lines):
        return None
    if any("PA=" in line and "PB=" in line and "PC=" in line and "PD=" in line for line in lines):
        return _cyclic_power_check(problem, lines)
    if any("angle(ABD)=angle(ACD)=" in line for line in lines):
        return _cyclic_equal_angle_check(problem, lines)
    return None


def _cyclic_power_check(problem: Problem, lines: tuple[str, ...]):
    given = next(line for line in lines if line.startswith("given:") and "PA=" in line and "PD=" in line)
    derive = next((line for line in lines if line.startswith("derive_property: equation=") and "*" in line), None)
    match = re.search(
        r"PA=([−-]?\d[\d,]*), PB=([−-]?\d[\d,]*), PC=([−-]?\d[\d,]*), PD=([−-]?\d[\d,]*(?:/\d[\d,]*)?)",
        given,
    )
    derive_match = re.search(
        r"equation=([−-]?\d[\d,]*)\*([−-]?\d[\d,]*)=([−-]?\d[\d,]*)\*([−-]?\d[\d,]*(?:/\d[\d,]*)?)",
        derive or "",
    )
    if match is None or derive_match is None:
        return unknown_check(
            id="geometry_cyclic_predicate",
            backend="python_exact",
            kind="cyclic_power_predicate",
            message="could not parse cyclic equal-power leaf",
        )
    pa, pb, pc = (_parse_int(match.group(i)) for i in (1, 2, 3))
    pd = _parse_fraction(match.group(4))
    left = Fraction(pa * pb)
    right = Fraction(pc) * pd
    errors: list[str] = []
    derived = (
        Fraction(_parse_int(derive_match.group(1)) * _parse_int(derive_match.group(2))),
        Fraction(_parse_int(derive_match.group(3))) * _parse_fraction(derive_match.group(4)),
    )
    if derived != (left, right):
        errors.append(f"derive products {derived} do not match givens {(left, right)}")
    if left != right:
        errors.append(f"PA*PB={left}, PC*PD={right}")
    if not _contains_final(lines, "cyclic(A,B,C,D)"):
        errors.append("final cyclic predicate is missing")
    # Answer channel carries the common power PA*PB (the load-bearing scalar the
    # cyclic converse hinges on), recomputed independently and pinned here.
    power = pa * pb
    power_line = next((l for l in lines if l.startswith("derive_property: power=PA*PB=")), None)
    power_match = re.search(
        r"power=PA\*PB=([−-]?\d[\d,]*)\*([−-]?\d[\d,]*)=([−-]?\d[\d,]*)", power_line or ""
    )
    if power_match is None:
        errors.append("missing or unparseable power=PA*PB derive line")
    else:
        if (_parse_int(power_match.group(1)), _parse_int(power_match.group(2))) != (pa, pb):
            errors.append("power derive operands do not match givens")
        if _parse_int(power_match.group(3)) != power:
            errors.append(f"power derive reports {power_match.group(3)}, expected {power}")
    if _answer_fraction(problem) != Fraction(power):
        errors.append(f"answer={problem.answer!r}, expected common power PA*PB={power}")
    if errors:
        return _geometry_refuted(
            "geometry_cyclic_predicate",
            "cyclic_power_predicate",
            "cyclic equal-power predicate failed exact recomputation",
            errors,
        )
    return _geometry_verified(
        "geometry_cyclic_predicate",
        "cyclic_power_predicate",
        f"verified equal powers PA*PB=PC*PD={left} and answer power={power}",
    )


def _cyclic_equal_angle_check(problem: Problem, lines: tuple[str, ...]):
    given = next(line for line in lines if line.startswith("given:") and "angle(ABD)=angle(ACD)=" in line)
    derive = next((line for line in lines if line.startswith("derive_property: angle(ABD)=angle(ACD)=")), None)
    given_match = re.search(r"angle\(ABD\)=angle\(ACD\)=([−-]?\d[\d,]*)°", given)
    derive_match = re.search(r"angle\(ABD\)=angle\(ACD\)=([−-]?\d[\d,]*)°", derive or "")
    if given_match is None or derive_match is None:
        return unknown_check(
            id="geometry_cyclic_predicate",
            backend="python_exact",
            kind="cyclic_equal_angle_predicate",
            message="could not parse cyclic equal-angle leaf",
        )
    angle = _parse_int(given_match.group(1))
    reported = _parse_int(derive_match.group(1))
    errors: list[str] = []
    if reported != angle:
        errors.append(f"derive angle {reported} does not match given {angle}")
    if not _contains_final(lines, "cyclic(A,B,C,D)"):
        errors.append("final cyclic predicate is missing")
    # Answer channel carries the central arc angle_AD = 2*inscribed, recomputed here.
    arc = 2 * angle
    arc_line = next((l for l in lines if l.startswith("derive_property: arc_AD=")), None)
    arc_match = re.search(r"arc_AD=2\*([−-]?\d[\d,]*)°=([−-]?\d[\d,]*)°", arc_line or "")
    if arc_match is None:
        errors.append("missing or unparseable arc_AD derive line")
    else:
        if _parse_int(arc_match.group(1)) != angle:
            errors.append("arc_AD derive operand does not match given inscribed angle")
        if _parse_int(arc_match.group(2)) != arc:
            errors.append(f"arc_AD derive reports {arc_match.group(2)}, expected {arc}")
    if _answer_fraction(problem) != Fraction(arc):
        errors.append(f"answer={problem.answer!r}, expected central arc 2*angle={arc}")
    if errors:
        return _geometry_refuted(
            "geometry_cyclic_predicate",
            "cyclic_equal_angle_predicate",
            "cyclic equal-angle predicate failed exact recomputation",
            errors,
        )
    return _geometry_verified(
        "geometry_cyclic_predicate",
        "cyclic_equal_angle_predicate",
        f"verified equal directed angles at {angle}° and central arc {arc}°",
    )


def _tangent_parallel_check(problem: Problem, lines: tuple[str, ...]):
    if any("goal: parallel(l,m)" in line for line in lines):
        return _parallel_boundary_check(problem, lines)
    if any("goal: tangent(PA,circle)" in line for line in lines):
        return _tangent_boundary_check(problem, lines)
    return None


def _parallel_boundary_check(problem: Problem, lines: tuple[str, ...]):
    given = next((line for line in lines if line.startswith("given: angle(l,t)=angle(m,t)=")), None)
    derive = next((line for line in lines if line.startswith("derive_property: angle(l,t)-angle(m,t)=")), None)
    match = re.search(r"angle\(l,t\)=angle\(m,t\)=([−-]?\d[\d,]*)°", given or "")
    if match is None or derive is None:
        return unknown_check(
            id="geometry_parallel_predicate",
            backend="python_exact",
            kind="parallel_angle_predicate",
            message="could not parse parallel angle predicate",
        )
    theta = _parse_int(match.group(1))
    errors: list[str] = []
    if "0° mod 180" not in derive:
        errors.append("derive line does not expose zero directed-angle difference")
    if not _contains_final(lines, "parallel(l,m)"):
        errors.append("final parallel predicate is missing")
    # Answer channel carries the same-side interior angle 180-theta, recomputed here.
    co_interior = 180 - theta
    co_line = next((l for l in lines if l.startswith("derive_property: co_interior=")), None)
    co_match = re.search(r"co_interior=180°-([−-]?\d[\d,]*)°=([−-]?\d[\d,]*)°", co_line or "")
    if co_match is None:
        errors.append("missing or unparseable co_interior derive line")
    else:
        if _parse_int(co_match.group(1)) != theta:
            errors.append("co_interior derive operand does not match given angle")
        if _parse_int(co_match.group(2)) != co_interior:
            errors.append(f"co_interior derive reports {co_match.group(2)}, expected {co_interior}")
    if _answer_fraction(problem) != Fraction(co_interior):
        errors.append(f"answer={problem.answer!r}, expected co-interior 180-theta={co_interior}")
    if errors:
        return _geometry_refuted(
            "geometry_parallel_predicate",
            "parallel_angle_predicate",
            "parallel angle predicate failed exact recomputation",
            errors,
        )
    return _geometry_verified(
        "geometry_parallel_predicate",
        "parallel_angle_predicate",
        f"verified corresponding angles {theta}° and co-interior {co_interior}°",
    )


def _tangent_boundary_check(problem: Problem, lines: tuple[str, ...]):
    given = next((line for line in lines if line.startswith("given: secant(PBC)")), None)
    derive = next((line for line in lines if line.startswith("derive_property: equation=") and "^2=" in line and "*" in line), None)
    match = re.search(r"PA=([−-]?\d[\d,]*), PB=([−-]?\d[\d,]*), PC=([−-]?\d[\d,]*)", given or "")
    derive_match = re.search(r"equation=([−-]?\d[\d,]*)\^2=([−-]?\d[\d,]*)\*([−-]?\d[\d,]*)", derive or "")
    if match is None or derive_match is None:
        return unknown_check(
            id="geometry_tangent_predicate",
            backend="python_exact",
            kind="tangent_power_predicate",
            message="could not parse tangent-secant predicate",
        )
    pa, pb, pc = (_parse_int(match.group(i)) for i in (1, 2, 3))
    da, db, dc = (_parse_int(derive_match.group(i)) for i in (1, 2, 3))
    errors: list[str] = []
    if (da, db, dc) != (pa, pb, pc):
        errors.append(f"derive operands {(da, db, dc)} do not match givens {(pa, pb, pc)}")
    if pa * pa != pb * pc:
        errors.append(f"PA^2={pa * pa}, PB*PC={pb * pc}")
    if not _contains_final(lines, "tangent(PA,circle)"):
        errors.append("final tangent predicate is missing")
    # Answer channel carries the tangent length PA=sqrt(PB*PC); recompute the
    # integer root independently and confirm it squares back to PB*PC.
    root = math.isqrt(pb * pc)
    sqrt_line = next((l for l in lines if l.startswith("derive_property: PA=sqrt(PB*PC)=")), None)
    sqrt_match = re.search(r"PA=sqrt\(PB\*PC\)=([−-]?\d[\d,]*)", sqrt_line or "")
    if sqrt_match is None:
        errors.append("missing or unparseable PA=sqrt(PB*PC) derive line")
    elif _parse_int(sqrt_match.group(1)) != root:
        errors.append(f"PA derive reports {sqrt_match.group(1)}, expected {root}")
    if root * root != pb * pc:
        errors.append(f"PB*PC={pb * pc} is not a perfect square")
    if _answer_fraction(problem) != Fraction(root):
        errors.append(f"answer={problem.answer!r}, expected tangent PA=sqrt(PB*PC)={root}")
    if errors:
        return _geometry_refuted(
            "geometry_tangent_predicate",
            "tangent_power_predicate",
            "tangent-secant predicate failed exact recomputation",
            errors,
        )
    return _geometry_verified(
        "geometry_tangent_predicate",
        "tangent_power_predicate",
        f"verified tangent power PA^2=PB*PC={pa * pa} and PA={root}",
    )


def _miquel_check(problem: Problem, lines: tuple[str, ...]):
    """Recompute the Miquel-configuration shared-chord directed angle mod 180.

    Stage 21.7 samples a directed configuration angle beyond [0,180); the
    load-bearing computation is the mod-180 normalization the Miquel point's
    shared chords all agree on. The answer channel carries the reduced angle.
    """
    derive = next((l for l in lines if l.startswith("derive_property: miquel_angle=")), None)
    if derive is None:
        return None
    match = re.search(r"miquel_angle=([−-]?\d[\d,]*)° mod 180=([−-]?\d[\d,]*)°", derive)
    if match is None:
        return unknown_check(
            id="geometry_miquel_configuration",
            backend="python_exact",
            kind="miquel_shared_chord_angle",
            message="could not parse Miquel shared-chord angle leaf",
        )
    angle = _parse_int(match.group(1))
    reported = _parse_int(match.group(2))
    expected = angle % 180
    errors: list[str] = []
    if reported != expected:
        errors.append(f"miquel_angle reduces to {reported}, expected {angle} mod 180={expected}")
    if not any(line.startswith("check: final ") and "M" in line for line in lines):
        errors.append("final Miquel membership predicate is missing")
    if _answer_fraction(problem) != Fraction(expected):
        errors.append(f"answer={problem.answer!r}, expected Miquel angle mod 180={expected}")
    if errors:
        return _geometry_refuted(
            "geometry_miquel_configuration",
            "miquel_shared_chord_angle",
            "Miquel shared-chord angle failed exact recomputation",
            errors,
        )
    return _geometry_verified(
        "geometry_miquel_configuration",
        "miquel_shared_chord_angle",
        f"recomputed Miquel shared-chord angle {angle} mod 180={expected}",
    )


def _auxiliary_construction_check(problem: Problem, lines: tuple[str, ...]):
    if any("goal: construct X on circle" in line for line in lines):
        return _point_on_circle_check(problem, lines)
    if any("goal: construct midpoint X" in line for line in lines):
        return _midpoint_check(problem, lines)
    if any("goal: construct foot H" in line for line in lines):
        return _perpendicular_foot_check(problem, lines)
    if any("goal: construct parallel(m,l)" in line for line in lines):
        return _parallel_through_point_check(problem, lines)
    return None


def _point_on_circle_check(problem: Problem, lines: tuple[str, ...]):
    # The circle is given by its DIAMETER; the construction's load-bearing scalar
    # is the radius R=diameter/2 (the distance OX the witness point achieves),
    # recomputed independently and carried in the answer channel.
    given = next((line for line in lines if line.startswith("given: circle(O), diameter=")), None)
    r_derive = next((line for line in lines if line.startswith("derive_property: R=diameter/2=")), None)
    ox_derive = next((line for line in lines if line.startswith("derive_property: OX=R=")), None)
    diameter_match = re.search(r"diameter=([−-]?\d[\d,]*)", given or "")
    r_match = re.search(r"R=diameter/2=([−-]?\d[\d,]*)/2=([−-]?\d[\d,]*)", r_derive or "")
    ox_match = re.search(r"OX=R=([−-]?\d[\d,]*)", ox_derive or "")
    if diameter_match is None or r_match is None or ox_match is None:
        return unknown_check(
            id="geometry_auxiliary_construction",
            backend="python_exact",
            kind="circle_membership_construction",
            message="could not parse point-on-circle construction",
        )
    diameter = _parse_int(diameter_match.group(1))
    errors: list[str] = []
    if diameter <= 0 or diameter % 2 != 0:
        errors.append(f"diameter must be a positive even integer, got {diameter}")
    radius = diameter // 2
    if _parse_int(r_match.group(1)) != diameter or _parse_int(r_match.group(2)) != radius:
        errors.append(f"R=diameter/2 derive does not recompute to {radius}")
    if _parse_int(ox_match.group(1)) != radius:
        errors.append(f"reported OX={ox_match.group(1)}, expected R={radius}")
    if not _contains_final(lines, "X in circle(O,R)"):
        errors.append("final circle membership predicate is missing")
    if _answer_fraction(problem) != Fraction(radius):
        errors.append(f"answer={problem.answer!r}, expected radius diameter/2={radius}")
    if errors:
        return _geometry_refuted(
            "geometry_auxiliary_construction",
            "circle_membership_construction",
            "point-on-circle construction failed exact recomputation",
            errors,
        )
    return _geometry_verified(
        "geometry_auxiliary_construction",
        "circle_membership_construction",
        f"verified R=diameter/2={radius} and OX=R with positive radius",
    )


def _midpoint_check(problem: Problem, lines: tuple[str, ...]):
    given = next((line for line in lines if line.startswith("given: line(AB), AX:XB=1:1")), None)
    derive = next((line for line in lines if line.startswith("derive_property: AX=XB=AB/2=")), None)
    given_match = re.search(r"AB=([−-]?\d[\d,]*)", given or "")
    derive_match = re.search(r"AX=XB=AB/2=([−-]?\d[\d,]*)/2=([−-]?\d[\d,]*)", derive or "")
    if given_match is None or derive_match is None:
        return unknown_check(
            id="geometry_auxiliary_construction",
            backend="python_exact",
            kind="midpoint_construction",
            message="could not parse midpoint construction",
        )
    ab = _parse_int(given_match.group(1))
    half = _parse_int(derive_match.group(2))
    errors: list[str] = []
    if ab <= 0 or half <= 0:
        errors.append(f"segment lengths must be positive, got AB={ab}, AX={half}")
    if _parse_int(derive_match.group(1)) != ab:
        errors.append(f"derive AB operand {derive_match.group(1)} does not match given AB={ab}")
    if 2 * half != ab:
        errors.append(f"2*AX={2 * half}, AB={ab}")
    if not _contains_final(lines, "midpoint(X,AB)"):
        errors.append("final midpoint predicate is missing")
    # Answer channel carries the computed half-length AX=AB/2.
    if _answer_fraction(problem) != Fraction(half):
        errors.append(f"answer={problem.answer!r}, expected AX=AB/2={half}")
    if errors:
        return _geometry_refuted(
            "geometry_auxiliary_construction",
            "midpoint_construction",
            "midpoint construction failed exact recomputation",
            errors,
        )
    return _geometry_verified(
        "geometry_auxiliary_construction",
        "midpoint_construction",
        f"verified AX=XB=AB/2={half} and AB={ab}",
    )


def _perpendicular_foot_check(problem: Problem, lines: tuple[str, ...]):
    given = next((line for line in lines if line.startswith("given: point(P), line(l), angle(PH,l)=")), None)
    match = re.search(r"angle\(PH,l\)=([−-]?\d[\d,]*)°", given or "")
    theta_match = re.search(r"angle\(l,t\)=([−-]?\d[\d,]*)°", given or "")
    orient_line = next((l for l in lines if l.startswith("derive_property: angle(PH,t)=")), None)
    orient_match = re.search(r"angle\(PH,t\)=\(([−-]?\d[\d,]*)°\+90°\) mod 180=([−-]?\d[\d,]*)°", orient_line or "")
    if match is None or theta_match is None or orient_match is None:
        return unknown_check(
            id="geometry_auxiliary_construction",
            backend="python_exact",
            kind="perpendicular_foot_construction",
            message="could not parse perpendicular foot construction",
        )
    angle = _parse_int(match.group(1))
    theta = _parse_int(theta_match.group(1))
    errors: list[str] = []
    if angle % 180 != 90:
        errors.append(f"angle(PH,l)={angle}°, expected 90° mod 180")
    if not _contains_final(lines, "perpendicular(PH,l) and H in l"):
        errors.append("final perpendicular-foot predicate is missing")
    # Answer channel carries angle(PH,t)=(angle(l,t)+90) mod 180, recomputed here.
    orient = (theta + 90) % 180
    if _parse_int(orient_match.group(1)) != theta:
        errors.append("orientation derive operand does not match given angle(l,t)")
    if _parse_int(orient_match.group(2)) != orient:
        errors.append(f"orientation derive reports {orient_match.group(2)}, expected {orient}")
    if _answer_fraction(problem) != Fraction(orient):
        errors.append(f"answer={problem.answer!r}, expected angle(PH,t)=(theta+90) mod 180={orient}")
    if errors:
        return _geometry_refuted(
            "geometry_auxiliary_construction",
            "perpendicular_foot_construction",
            "perpendicular foot construction failed exact recomputation",
            errors,
        )
    return _geometry_verified(
        "geometry_auxiliary_construction",
        "perpendicular_foot_construction",
        f"verified perpendicular foot 90° and orientation angle(PH,t)={orient}°",
    )


def _parallel_through_point_check(problem: Problem, lines: tuple[str, ...]):
    given = next((line for line in lines if line.startswith("given: point(P), line(l), angle(l,t)=")), None)
    derive = next((line for line in lines if line.startswith("derive_property: angle(m,t)=")), None)
    given_match = re.search(r"angle\(l,t\)=([−-]?\d[\d,]*)°", given or "")
    derive_match = re.search(r"angle\(m,t\)=([−-]?\d[\d,]*)°=angle\(l,t\)", derive or "")
    if given_match is None or derive_match is None:
        return unknown_check(
            id="geometry_auxiliary_construction",
            backend="python_exact",
            kind="parallel_construction",
            message="could not parse parallel-through-point construction",
        )
    theta = _parse_int(given_match.group(1))
    reported = _parse_int(derive_match.group(1))
    errors: list[str] = []
    if reported != theta:
        errors.append(f"copied angle {reported} does not match source {theta}")
    if not _contains_final(lines, "parallel(m,l)"):
        errors.append("final parallel construction predicate is missing")
    # Answer channel carries the same-side interior angle 180-theta, recomputed here.
    co_interior = 180 - theta
    co_line = next((l for l in lines if l.startswith("derive_property: co_interior=")), None)
    co_match = re.search(r"co_interior=180°-([−-]?\d[\d,]*)°=([−-]?\d[\d,]*)°", co_line or "")
    if co_match is None:
        errors.append("missing or unparseable co_interior derive line")
    else:
        if _parse_int(co_match.group(1)) != theta:
            errors.append("co_interior derive operand does not match given angle")
        if _parse_int(co_match.group(2)) != co_interior:
            errors.append(f"co_interior derive reports {co_match.group(2)}, expected {co_interior}")
    if _answer_fraction(problem) != Fraction(co_interior):
        errors.append(f"answer={problem.answer!r}, expected co-interior 180-theta={co_interior}")
    if errors:
        return _geometry_refuted(
            "geometry_auxiliary_construction",
            "parallel_construction",
            "parallel-through-point construction failed exact recomputation",
            errors,
        )
    return _geometry_verified(
        "geometry_auxiliary_construction",
        "parallel_construction",
        f"verified copied angle {theta}° and co-interior {co_interior}°",
    )


def _spiral_similarity_check(problem: Problem, lines: tuple[str, ...]):
    if any("goal: spiral_scale k" in line for line in lines):
        given = next((line for line in lines if line.startswith("given: AB=") and "CD=" in line), None)
        final = next((line for line in lines if line.startswith("check: final scale=")), None)
        match = re.search(r"AB=([−-]?\d[\d,]*), CD=([−-]?\d[\d,]*)", given or "")
        final_match = re.search(r"scale=([−-]?\d[\d,]*(?:/\d[\d,]*)?)", final or "")
        if match is None or final_match is None:
            return unknown_check(
                id="geometry_spiral_similarity",
                backend="python_exact",
                kind="spiral_scale",
                message="could not parse spiral scale leaf",
            )
        ab = _parse_int(match.group(1))
        cd = _parse_int(match.group(2))
        expected = Fraction(cd, ab) if ab else None
        reported = _parse_fraction(final_match.group(1))
        answer = _answer_fraction(problem)
        errors: list[str] = []
        if ab <= 0 or cd <= 0:
            errors.append(f"segment lengths must be positive, got AB={ab}, CD={cd}")
        if expected is not None and reported != expected:
            errors.append(f"scale reports {reported}, expected {expected}")
        if expected is not None and answer != expected:
            errors.append(f"answer={problem.answer!r}, expected {expected}")
        if errors:
            return _geometry_refuted(
                "geometry_spiral_similarity",
                "spiral_scale",
                "spiral scale leaf failed exact recomputation",
                errors,
            )
        return _geometry_verified(
            "geometry_spiral_similarity",
            "spiral_scale",
            f"recomputed spiral scale CD/AB={cd}/{ab}={expected}",
        )

    if any("goal: spiral_angle" in line for line in lines):
        given = next((line for line in lines if line.startswith("given: oriented_segments") and "angle(AB,CD)=" in line), None)
        final = next((line for line in lines if line.startswith("check: final spiral_angle=")), None)
        given_match = re.search(r"angle\(AB,CD\)=([−-]?\d[\d,]*)°", given or "")
        final_match = re.search(r"spiral_angle=([−-]?\d[\d,]*)°", final or "")
        if given_match is None or final_match is None:
            return unknown_check(
                id="geometry_spiral_similarity",
                backend="python_exact",
                kind="spiral_angle",
                message="could not parse spiral angle leaf",
            )
        angle = _parse_int(given_match.group(1))
        reported = _parse_int(final_match.group(1))
        answer = _answer_fraction(problem)
        errors: list[str] = []
        if reported != angle:
            errors.append(f"spiral angle reports {reported}, expected {angle}")
        if answer != Fraction(angle):
            errors.append(f"answer={problem.answer!r}, expected {angle}°")
        if errors:
            return _geometry_refuted(
                "geometry_spiral_similarity",
                "spiral_angle",
                "spiral angle leaf failed exact recomputation",
                errors,
            )
        return _geometry_verified(
            "geometry_spiral_similarity",
            "spiral_angle",
            f"verified spiral angle equals directed angle {angle}°",
        )
    return None


def _simson_coordinate_check(problem: Problem, lines: tuple[str, ...]):
    """Recompute the sampled right-triangle Simson pedal model (stage 21.8).

    A=(0,0) is the right angle, B=(b,0), C=(0,c), and P=(b,c) is the antipode of
    A on the circumcircle (BC is a diameter, center=(b/2,c/2)). The pedal feet
    are Z=B, Y=C, and X = orthogonal projection of P onto BC = (b^3/S, c^3/S)
    with S=b^2+c^2. All three are collinear on line c*x+b*y=b*c. The answer
    channel carries the computed foot X, recomputed here from (b,c) alone.
    """
    # Engage only on the Simson pedal shape (right angle at A, B on the x-axis,
    # and an explicit antipode P) so unrelated A=(0,0) coordinate leaves (e.g.
    # the squared-distance leaf of stage 18.5) are left to their own oracle.
    given = next(
        (line for line in lines if line.startswith("given: A=(0,0), B=(") and ", P=(" in line),
        None,
    )
    if given is None:
        return None
    gm = re.search(
        r"given: A=\(0,0\), B=\(([−-]?\d[\d,]*),0\), C=\(0,([−-]?\d[\d,]*)\), "
        r"P=\(([−-]?\d[\d,]*),([−-]?\d[\d,]*)\)",
        given,
    )
    if gm is None:
        return unknown_check(
            id="geometry_simson_coordinate",
            backend="python_exact",
            kind="simson_coordinate_model",
            message="could not parse Simson coordinate model givens",
        )
    b = _parse_int(gm.group(1))
    c = _parse_int(gm.group(2))
    px, py = _parse_int(gm.group(3)), _parse_int(gm.group(4))
    errors: list[str] = []
    if b <= 0 or c <= 0:
        errors.append(f"legs must be positive, got b={b}, c={c}")
    if (px, py) != (b, c):
        errors.append(f"P=({px},{py}) must be the antipode of A at (b,c)=({b},{c})")
    s = b * b + c * c
    x0 = Fraction(b ** 3, s)
    x1 = Fraction(c ** 3, s)
    # P=(b,c) lies on the circumcircle center=(b/2,c/2) iff (b/2)^2+(c/2)^2==R^2,
    # which holds identically; guaranteed structurally by P==(b,c) above.
    foot = next((line for line in lines if line.startswith("derive_property: foot_X=")), None)
    fm = re.search(
        r"foot_X=\(b³/S,c³/S\)=\(([−-]?\d[\d,]*)³/([−-]?\d[\d,]*),"
        r"([−-]?\d[\d,]*)³/([−-]?\d[\d,]*)\)=\(([^,]+),([^)]+)\)",
        foot or "",
    )
    if fm is None:
        errors.append("missing or unparseable foot_X derive line")
    else:
        if (_parse_int(fm.group(1)), _parse_int(fm.group(2))) != (b, s):
            errors.append("foot_X x-operands do not match (b, S)")
        if (_parse_int(fm.group(3)), _parse_int(fm.group(4))) != (c, s):
            errors.append("foot_X y-operands do not match (c, S)")
        if (_parse_fraction(fm.group(5)), _parse_fraction(fm.group(6))) != (x0, x1):
            errors.append(f"foot_X derive reports ({fm.group(5)},{fm.group(6)}), expected ({x0},{x1})")
    # Collinearity: X must lie on line BC (c*x + b*y = b*c); Z=B and Y=C do too.
    if c * x0 + b * x1 != b * c:
        errors.append("foot X does not lie on line BC (feet not collinear)")
    if not any(
        _contains_final(lines, pred)
        for pred in ("collinear(X,Y,Z)", "ordered_collinear(Z,X,Y)", "simson_line(X,Y,Z)")
    ):
        errors.append("final Simson collinearity predicate is missing")
    am = re.fullmatch(r"\(([^,]+),([^)]+)\)", problem.answer.strip())
    if am is None:
        errors.append(f"answer={problem.answer!r} is not a coordinate pair")
    elif (_parse_fraction(am.group(1)), _parse_fraction(am.group(2))) != (x0, x1):
        errors.append(f"answer={problem.answer!r}, expected foot X=({x0},{x1})")
    if errors:
        return _geometry_refuted(
            "geometry_simson_coordinate",
            "simson_coordinate_model",
            "Simson coordinate leaf failed exact recomputation",
            errors,
        )
    return _geometry_verified(
        "geometry_simson_coordinate",
        "simson_coordinate_model",
        f"verified P=(b,c) on circumcircle and pedal foot X=({x0},{x1}) collinear on line BC",
    )


def _euler_ninepoint_check(problem: Problem, lines: tuple[str, ...]):
    if any("goal: ON" in line for line in lines):
        given = next((line for line in lines if line.startswith("given: OH=")), "")
        final = next((line for line in lines if line.startswith("check: final ON=")), "")
        given_match = re.search(r"OH=([−-]?\d[\d,]*)", given)
        final_match = re.search(r"ON=([−-]?\d[\d,]*(?:/\d[\d,]*)?)", final)
        if given_match is None or final_match is None:
            return unknown_check(id="geometry_euler_ninepoint", backend="python_exact", kind="orthocenter_midpoint", message="could not parse Euler midpoint leaf")
        oh = _parse_int(given_match.group(1))
        expected = Fraction(oh, 2)
        reported = _parse_fraction(final_match.group(1))
        answer = _answer_fraction(problem)
        errors = []
        if oh <= 0:
            errors.append(f"OH must be positive, got {oh}")
        if reported != expected or answer != expected:
            errors.append(f"ON reported={reported}, answer={answer}, expected OH/2={expected}")
        if errors:
            return _geometry_refuted("geometry_euler_ninepoint", "orthocenter_midpoint", "Euler midpoint leaf failed exact recomputation", errors)
        return _geometry_verified("geometry_euler_ninepoint", "orthocenter_midpoint", f"recomputed ON=OH/2={expected}")

    if any("goal: GH" in line for line in lines):
        given = next((line for line in lines if "OG=" in line and line.startswith("given: centroid G")), "")
        final = next((line for line in lines if line.startswith("check: final GH=")), "")
        given_match = re.search(r"OG=([−-]?\d[\d,]*)", given)
        final_match = re.search(r"GH=([−-]?\d[\d,]*)", final)
        if given_match is None or final_match is None:
            return unknown_check(id="geometry_euler_ninepoint", backend="python_exact", kind="centroid_segment", message="could not parse centroid segment leaf")
        og = _parse_int(given_match.group(1))
        expected = 2 * og
        reported = _parse_int(final_match.group(1))
        answer = _answer_fraction(problem)
        errors = []
        if og <= 0:
            errors.append(f"OG must be positive, got {og}")
        if reported != expected or answer != Fraction(expected):
            errors.append(f"GH reported={reported}, answer={answer}, expected 2*OG={expected}")
        if errors:
            return _geometry_refuted("geometry_euler_ninepoint", "centroid_segment", "centroid segment leaf failed exact recomputation", errors)
        return _geometry_verified("geometry_euler_ninepoint", "centroid_segment", f"recomputed GH=2*OG={expected}")

    if any("goal: nine_point_radius" in line for line in lines):
        given = next((line for line in lines if line.startswith("given: circumradius R=")), None)
        final = next((line for line in lines if line.startswith("check: final nine_point_radius=")), None)
        match = re.search(r"R=([−-]?\d[\d,]*)", given or "")
        final_match = re.search(r"nine_point_radius=([−-]?\d[\d,]*(?:/\d[\d,]*)?)", final or "")
        if match is None or final_match is None:
            return unknown_check(
                id="geometry_euler_ninepoint",
                backend="python_exact",
                kind="nine_point_radius",
                message="could not parse nine-point radius leaf",
            )
        radius = _parse_int(match.group(1))
        expected = Fraction(radius, 2)
        reported = _parse_fraction(final_match.group(1))
        answer = _answer_fraction(problem)
        errors: list[str] = []
        if radius <= 0:
            errors.append(f"circumradius must be positive, got {radius}")
        if reported != expected:
            errors.append(f"nine-point radius reports {reported}, expected {expected}")
        if answer != expected:
            errors.append(f"answer={problem.answer!r}, expected {expected}")
        if errors:
            return _geometry_refuted(
                "geometry_euler_ninepoint",
                "nine_point_radius",
                "nine-point radius leaf failed exact recomputation",
                errors,
            )
        return _geometry_verified(
            "geometry_euler_ninepoint",
            "nine_point_radius",
            f"recomputed nine-point radius R/2={expected}",
        )

    if any("goal: OH" in line for line in lines):
        given = next((line for line in lines if line.startswith("given: centroid G") and "OG=" in line), None)
        final = next((line for line in lines if line.startswith("check: final OH=")), None)
        match = re.search(r"OG=([−-]?\d[\d,]*)", given or "")
        final_match = re.search(r"OH=([−-]?\d[\d,]*)", final or "")
        if match is None or final_match is None:
            return unknown_check(
                id="geometry_euler_ninepoint",
                backend="python_exact",
                kind="euler_line_ratio",
                message="could not parse Euler-line ratio leaf",
            )
        og = _parse_int(match.group(1))
        expected = 3 * og
        reported = _parse_int(final_match.group(1))
        answer = _answer_fraction(problem)
        errors: list[str] = []
        if og <= 0:
            errors.append(f"OG must be positive, got {og}")
        if reported != expected:
            errors.append(f"OH reports {reported}, expected {expected}")
        if answer != Fraction(expected):
            errors.append(f"answer={problem.answer!r}, expected {expected}")
        if errors:
            return _geometry_refuted(
                "geometry_euler_ninepoint",
                "euler_line_ratio",
                "Euler-line ratio leaf failed exact recomputation",
                errors,
            )
        return _geometry_verified(
            "geometry_euler_ninepoint",
            "euler_line_ratio",
            f"recomputed OH=3*OG={expected}",
        )
    return None


def _incenter_excenter_check(problem: Problem, lines: tuple[str, ...]):
    if any("goal: area(ABC)" in line for line in lines):
        given = next((line for line in lines if "side_lengths=" in line), "")
        final = next((line for line in lines if line.startswith("check: final area=")), "")
        match = re.search(r"side_lengths=\((\d[\d,]*),(\d[\d,]*),(\d[\d,]*)\), semiperimeter=(\d[\d,]*), inradius=(\d[\d,]*)", given)
        final_match = re.search(r"area=([−-]?\d[\d,]*(?:/\d[\d,]*)?)", final)
        if match is None or final_match is None:
            return unknown_check(id="geometry_incenter_excenter", backend="python_exact", kind="inradius_area", message="could not parse inradius area leaf")
        a, b, c, s, radius = (_parse_int(value) for value in match.groups())
        heron2 = s * (s - a) * (s - b) * (s - c)
        expected = s * radius
        reported = _parse_fraction(final_match.group(1))
        answer = _answer_fraction(problem)
        errors = []
        if min(a, b, c, s, radius) <= 0 or a + b <= c or a + c <= b or b + c <= a:
            errors.append("side/radius data do not define a strict positive triangle")
        if expected * expected != heron2:
            errors.append(f"Heron area^2={heron2}, but (r*s)^2={expected * expected}")
        if reported != expected or answer != expected:
            errors.append(f"area reported={reported}, answer={answer}, expected r*s={expected}")
        if errors:
            return _geometry_refuted("geometry_incenter_excenter", "inradius_area", "inradius-area leaf failed exact recomputation", errors)
        return _geometry_verified("geometry_incenter_excenter", "inradius_area", f"verified Heron area and r*s both equal {expected}")

    given = next((line for line in lines if line.startswith("given: triangle(ABC), angle(A)=")), None)
    final = next((line for line in lines if line.startswith("check: final angle(") or line.startswith("check: final supplement_angle(")), None)
    if given is None:
        return None
    given_match = re.search(r"angle\(A\)=([−-]?\d[\d,]*)°", given or "")
    final_match = re.search(r"=([−-]?\d[\d,]*(?:/\d[\d,]*)?)°$", final or "")
    if given_match is None or final_match is None:
        return unknown_check(
            id="geometry_incenter_excenter",
            backend="python_exact",
            kind="incenter_excenter_angle",
            message="could not parse incenter/excenter angle leaf",
        )
    a = _parse_int(given_match.group(1))
    reported = _parse_fraction(final_match.group(1))
    if "supplement_angle(" in (final or ""):
        expected = Fraction(90) + Fraction(a, 2)
    elif "angle(BIC)" in (final or ""):
        expected = Fraction(90) + Fraction(a, 2)
    else:
        expected = Fraction(90) - Fraction(a, 2)
    answer = _answer_fraction(problem)
    errors: list[str] = []
    if not 0 < a < 180:
        errors.append(f"angle A must be between 0° and 180°, got {a}")
    if reported != expected:
        errors.append(f"reported angle {reported}, expected {expected}")
    if answer != expected:
        errors.append(f"answer={problem.answer!r}, expected {expected}°")
    if errors:
        return _geometry_refuted(
            "geometry_incenter_excenter",
            "incenter_excenter_angle",
            "incenter/excenter angle leaf failed exact recomputation",
            errors,
        )
    return _geometry_verified(
        "geometry_incenter_excenter",
        "incenter_excenter_angle",
        f"recomputed angle formula from A={a}° to {expected}°",
    )


def _homothety_scale_check(problem: Problem, lines: tuple[str, ...]):
    given = next((line for line in lines if line.startswith("given: homothety h1 scale=")), None)
    final = next((line for line in lines if line.startswith("check: final composite_scale=")), None)
    if given is None and final is None:
        return None
    match = re.search(
        r"h1 scale=([−-]?\d[\d,]*(?:/\d[\d,]*)?), homothety h2 scale=([−-]?\d[\d,]*(?:/\d[\d,]*)?)",
        given or "",
    )
    final_match = re.search(r"composite_scale=([−-]?\d[\d,]*(?:/\d[\d,]*)?)", final or "")
    if match is None or final_match is None:
        return unknown_check(
            id="geometry_homothety_scale",
            backend="python_exact",
            kind="homothety_scale_composition",
            message="could not parse homothety scale composition",
        )
    k1 = _parse_fraction(match.group(1))
    k2 = _parse_fraction(match.group(2))
    expected = k1 * k2
    reported = _parse_fraction(final_match.group(1))
    answer = _answer_fraction(problem)
    errors: list[str] = []
    if k1 == 0 or k2 == 0:
        errors.append(f"homothety scales must be nonzero, got {k1}, {k2}")
    if reported != expected:
        errors.append(f"composite scale reports {reported}, expected {expected}")
    if answer != expected:
        errors.append(f"answer={problem.answer!r}, expected {expected}")
    if errors:
        return _geometry_refuted(
            "geometry_homothety_scale",
            "homothety_scale_composition",
            "homothety scale composition failed exact recomputation",
            errors,
        )
    return _geometry_verified(
        "geometry_homothety_scale",
        "homothety_scale_composition",
        f"recomputed composite scale {k1}*{k2}={expected}",
    )


def _barycentric_mass_check(problem: Problem, lines: tuple[str, ...]):
    if any("barycentric P=(0:" in line for line in lines):
        given = next((line for line in lines if line.startswith("given: barycentric P=(0:")), None)
        final = next((line for line in lines if line.startswith("check: final signed_ratio=")), None)
        match = re.search(r"P=\(0:([−-]?\d[\d,]*):([−-]?\d[\d,]*)\)", given or "")
        final_match = re.search(r"signed_ratio=([−-]?\d[\d,]*(?:/\d[\d,]*)?)", final or "")
        if match is None or final_match is None:
            return unknown_check(
                id="geometry_barycentric_mass",
                backend="python_exact",
                kind="barycentric_signed_section",
                message="could not parse signed barycentric leaf",
            )
        mb = _parse_int(match.group(1))
        neg_mc = _parse_int(match.group(2))
        expected = Fraction(-mb, abs(neg_mc)) if neg_mc < 0 else Fraction(-mb, neg_mc)
        reported = _parse_fraction(final_match.group(1))
        answer = _answer_fraction(problem)
        errors: list[str] = []
        if mb == 0 or neg_mc == 0:
            errors.append(f"barycentric side masses must be nonzero, got {mb}, {neg_mc}")
        if reported != expected:
            errors.append(f"signed ratio reports {reported}, expected {expected}")
        if answer != expected:
            errors.append(f"answer={problem.answer!r}, expected {expected}")
        if errors:
            return _geometry_refuted(
                "geometry_barycentric_mass",
                "barycentric_signed_section",
                "signed barycentric leaf failed exact recomputation",
                errors,
            )
        return _geometry_verified(
            "geometry_barycentric_mass",
            "barycentric_signed_section",
            f"recomputed signed ratio BP/PC={expected}",
        )

    if any("given: masses A:B:C=" in line for line in lines):
        given = next((line for line in lines if line.startswith("given: masses A:B:C=")), None)
        final = next((line for line in lines if line.startswith("check: final AP/PD=")), None)
        match = re.search(r"A:B:C=([−-]?\d[\d,]*):([−-]?\d[\d,]*):([−-]?\d[\d,]*)", given or "")
        final_match = re.search(r"AP/PD=([−-]?\d[\d,]*(?:/\d[\d,]*)?)", final or "")
        if match is None or final_match is None:
            return unknown_check(
                id="geometry_barycentric_mass",
                backend="python_exact",
                kind="mass_points_cevian",
                message="could not parse mass-points cevian leaf",
            )
        ma, mb, mc = (_parse_int(match.group(i)) for i in (1, 2, 3))
        expected = Fraction(mb + mc, ma) if ma else None
        reported = _parse_fraction(final_match.group(1))
        answer = _answer_fraction(problem)
        errors: list[str] = []
        if ma <= 0 or mb <= 0 or mc <= 0:
            errors.append(f"masses must be positive, got {(ma, mb, mc)}")
        if expected is not None and reported != expected:
            errors.append(f"AP/PD reports {reported}, expected {expected}")
        if expected is not None and answer != expected:
            errors.append(f"answer={problem.answer!r}, expected {expected}")
        if errors:
            return _geometry_refuted(
                "geometry_barycentric_mass",
                "mass_points_cevian",
                "mass-points cevian leaf failed exact recomputation",
                errors,
            )
        return _geometry_verified(
            "geometry_barycentric_mass",
            "mass_points_cevian",
            f"recomputed AP/PD=(mB+mC)/mA={expected}",
        )
    return None


def _complex_plane_check(problem: Problem, lines: tuple[str, ...]):
    if any("goal: image iz" in line for line in lines):
        given = next((line for line in lines if line.startswith("given: z=") and "rotation by i" in line), None)
        final = next((line for line in lines if line.startswith("check: final image=")), None)
        match = re.search(r"z=([−-]?\d[\d,]*)\+([−-]?\d[\d,]*)i", given or "")
        if match is None or final is None:
            return unknown_check(
                id="geometry_complex_plane",
                backend="python_exact",
                kind="complex_rotation",
                message="could not parse complex rotation leaf",
        )
        x, y = _parse_int(match.group(1)), _parse_int(match.group(2))
        expected = (-y, x)
        expected_text = f"({_fmt_int(expected[0])},{_fmt_int(expected[1])})"
        errors: list[str] = []
        if f"image={expected_text}" not in final.replace(" ", ""):
            errors.append(f"rotation image line {final!r} does not report expected {expected_text}")
        if _answer_text(problem).replace(" ", "") != expected_text.replace("−", "-"):
            errors.append(f"answer={problem.answer!r}, expected {expected_text}")
        if errors:
            return _geometry_refuted(
                "geometry_complex_plane",
                "complex_rotation",
                "complex rotation leaf failed exact recomputation",
                errors,
            )
        return _geometry_verified(
            "geometry_complex_plane",
            "complex_rotation",
            f"recomputed i({x}+{y}i)=({expected[0]},{expected[1]})",
        )

    if any("goal: angle(AOB)" in line for line in lines):
        given = next((line for line in lines if line.startswith("given: a,b on unit circle")), None)
        final = next((line for line in lines if line.startswith("check: final angle(AOB)=")), None)
        match = re.search(r"arg\(b/a\)=([−-]?\d[\d,]*)°", given or "")
        final_match = re.search(r"angle\(AOB\)=([−-]?\d[\d,]*)°", final or "")
        if match is None or final_match is None:
            return unknown_check(
                id="geometry_complex_plane",
                backend="python_exact",
                kind="complex_unit_angle",
                message="could not parse complex unit-circle angle leaf",
            )
        theta = _parse_int(match.group(1))
        reported = _parse_int(final_match.group(1))
        answer = _answer_fraction(problem)
        errors: list[str] = []
        if reported != theta:
            errors.append(f"angle reports {reported}, expected {theta}")
        if answer != Fraction(theta):
            errors.append(f"answer={problem.answer!r}, expected {theta}°")
        if errors:
            return _geometry_refuted(
                "geometry_complex_plane",
                "complex_unit_angle",
                "complex unit-circle angle leaf failed exact recomputation",
                errors,
            )
        return _geometry_verified(
            "geometry_complex_plane",
            "complex_unit_angle",
            f"verified central angle equals arg(b/a)={theta}°",
        )
    return None


def _is_distance_proof_assembly(lines: tuple[str, ...]) -> bool:
    return (
        any(line.startswith("lemma:") for line in lines)
        and any(line.startswith("depends_on:") for line in lines)
        and any(line.startswith("assemble:") for line in lines)
    )


def _coordinate_distance_check(problem: Problem, lines: tuple[str, ...]):
    given = next((line for line in lines if line.startswith("given:") and "A=(0,0)" in line and "B=(" in line), None)
    if given is None:
        return None

    has_distance_leaf = any("AB^2" in line for line in lines) or _expects_coordinate_oracle(lines)
    if not has_distance_leaf:
        return None

    match = re.search(r"B=\(([−-]?\d[\d,]*),([−-]?\d[\d,]*)\)", given)
    check_match = next(
        (
            re.fullmatch(r"check:\s+AB\^2=([−-]?\d[\d,]*)", line)
            for line in lines
            if line.startswith("check: AB^2=")
        ),
        None,
    )
    claim = next((line for line in lines if line.startswith("claim:") and "AB^2=" in line), "")
    leaf_id = _coordinate_distance_leaf_id(lines, claim)
    if match is None or check_match is None:
        return unknown_check(
            id="geometry_coordinate_distance",
            backend="python_exact",
            kind="exact_geometry_leaf",
            message="could not parse coordinate distance leaf from trace",
        )

    dx = _parse_int(match.group(1))
    dy = _parse_int(match.group(2))
    expected = dx * dx + dy * dy
    reported = _parse_int(check_match.group(1))
    answer = _answer_fraction(problem)

    errors: list[str] = []
    if f"{match.group(1)}^2+{match.group(2)}^2" not in claim:
        errors.append("claim does not expose the squared-distance operands from the givens")
    if reported != expected:
        errors.append(f"check reports AB^2={reported}, expected {expected}")
    # In a multi-leaf proof assembly the final answer legitimately combines this
    # distance leaf with sibling leaves (e.g. a CRT residue), so the assembled
    # answer need not equal AB^2. The leaf itself is still recomputed and pinned
    # by the `check: AB^2=` line above. Single-leaf distance problems keep the
    # answer==AB^2 obligation. (Mirrors nt_crt_pair's _is_proof_assembly_trace
    # answer-skip.)
    if not _is_distance_proof_assembly(lines) and answer != Fraction(expected):
        errors.append(f"answer={problem.answer!r}, expected {expected}")

    if errors:
        return refuted_check(
            id="geometry_coordinate_distance",
            backend="python_exact",
            kind="exact_geometry_leaf",
            message="coordinate squared-distance leaf failed exact recomputation",
            details=tuple(errors),
        )
    return verified_check(
        id="geometry_coordinate_distance",
        backend="python_exact",
        kind="exact_geometry_leaf",
        message=f"recomputed AB^2={dx}^2+{dy}^2={expected}",
        details=(
            (f"certifies_leaf={leaf_id}",)
            if leaf_id is not None
            else ()
        ),
    )


def _second_distance_check(problem: Problem, lines: tuple[str, ...]):
    """Honest 2-leaf geometry assembly: AB^2 + AC^2 for A=(0,0), B, C.

    The first squared-distance leaf (AB^2) is recomputed and bound by
    ``_coordinate_distance_check`` above. This checker independently recomputes
    the SECOND squared distance (AC^2) from the givens and pins the assembled
    answer to AB^2 + AC^2, so BOTH distance leaves are genuinely load-bearing:
    tampering either point, either check line, or the answer refutes. Fires only
    on the two-point assembly (``C=(...)`` given + an ``AC^2`` line), so ordinary
    single-distance geometry traces are untouched."""

    given = next(
        (line for line in lines if line.startswith("given:") and "A=(0,0)" in line and "B=(" in line and "C=(" in line),
        None,
    )
    if given is None:
        return None
    if not any("AC^2" in line for line in lines):
        return None

    b_match = re.search(r"B=\(([−-]?\d[\d,]*),([−-]?\d[\d,]*)\)", given)
    c_match = re.search(r"C=\(([−-]?\d[\d,]*),([−-]?\d[\d,]*)\)", given)
    ab_check = next((re.fullmatch(r"check:\s+AB\^2=([−-]?\d[\d,]*)", line) for line in lines if line.startswith("check: AB^2=")), None)
    ac_check = next((re.fullmatch(r"check:\s+AC\^2=([−-]?\d[\d,]*)", line) for line in lines if line.startswith("check: AC^2=")), None)
    claim = next((line for line in lines if line.startswith("claim:") and "AC^2=" in line), "")
    if b_match is None or c_match is None or ab_check is None or ac_check is None:
        return unknown_check(
            id="geometry_coordinate_distance_second",
            backend="python_exact",
            kind="exact_geometry_leaf",
            message="could not parse the second coordinate-distance leaf from trace",
        )

    bx, by = _parse_int(b_match.group(1)), _parse_int(b_match.group(2))
    cx, cy = _parse_int(c_match.group(1)), _parse_int(c_match.group(2))
    ab2 = bx * bx + by * by
    ac2 = cx * cx + cy * cy
    reported_ab = _parse_int(ab_check.group(1))
    reported_ac = _parse_int(ac_check.group(1))
    answer = _answer_fraction(problem)
    leaf_id = _matching_lemma_leaf(lines, ("AC^2",)) or _matching_lemma_leaf(lines, ("distance",))

    errors: list[str] = []
    if f"{c_match.group(1)}^2+{c_match.group(2)}^2" not in claim:
        errors.append("claim does not expose the second squared-distance operands from the givens")
    if reported_ac != ac2:
        errors.append(f"check reports AC^2={reported_ac}, expected {ac2}")
    if reported_ab != ab2:
        errors.append(f"check reports AB^2={reported_ab}, expected {ab2}")
    if answer != Fraction(ab2 + ac2):
        errors.append(f"answer={problem.answer!r}, expected AB^2+AC^2={ab2 + ac2}")

    if errors:
        return refuted_check(
            id="geometry_coordinate_distance_second",
            backend="python_exact",
            kind="exact_geometry_leaf",
            message="second coordinate squared-distance leaf failed exact recomputation",
            details=tuple(errors),
        )
    return verified_check(
        id="geometry_coordinate_distance_second",
        backend="python_exact",
        kind="exact_geometry_leaf",
        message=f"recomputed AC^2={cx}^2+{cy}^2={ac2}; assembled AB^2+AC^2={ab2 + ac2}",
        details=(f"certifies_leaf={leaf_id}",) if leaf_id is not None else (),
    )


def _triangle_area_check(problem: Problem, lines: tuple[str, ...]):
    """Honest nondegeneracy-witness leaf for the proof-repair assembly (30.11).

    For the right-triangle witness A=(0,0), B=(bx,0), C=(0,cy), twice the area is
    |bx*cy|. This checker recomputes that area2 from the coordinates and pins the
    answer to it, providing the nondegeneracy WITNESS (area2>0 => nondegenerate).
    It pairs with ``theorem_dependency_repair`` (the repair-before-use leaf) to
    form a genuine two-leaf assembly: this leaf PROVES the missing precondition,
    the repair leaf APPLIES the theorem after it. Fires only on a
    ``triangle_area2`` prove_leaf, so other geometry traces are untouched."""

    leaf = next((line for line in lines if line.startswith("prove_leaf:") and "triangle_area2" in line), None)
    if leaf is None:
        return None
    match = re.search(r"bx=([−-]?\d[\d,]*)\s+cy=([−-]?\d[\d,]*)\s+area2=([−-]?\d[\d,]*)", leaf)
    if match is None:
        return unknown_check(
            id="geometry_triangle_area",
            backend="python_exact",
            kind="exact_geometry_leaf",
            message="could not parse the triangle area2 witness leaf",
        )
    bx = _parse_int(match.group(1))
    cy = _parse_int(match.group(2))
    claimed = _parse_int(match.group(3))
    expected = abs(bx * cy)
    answer = _answer_fraction(problem)
    leaf_id = _matching_lemma_leaf(lines, ("area",))

    errors: list[str] = []
    if claimed != expected:
        errors.append(f"leaf reports area2={claimed}, expected |bx*cy|={expected}")
    if expected == 0:
        errors.append("degenerate witness: area2=0 does not prove nondegeneracy")
    if answer != Fraction(expected):
        errors.append(f"answer={problem.answer!r}, expected area2={expected}")

    if errors:
        return refuted_check(
            id="geometry_triangle_area",
            backend="python_exact",
            kind="exact_geometry_leaf",
            message="triangle area2 nondegeneracy witness failed exact recomputation",
            details=tuple(errors),
        )
    return verified_check(
        id="geometry_triangle_area",
        backend="python_exact",
        kind="exact_geometry_leaf",
        message=f"recomputed area2=|{bx}*{cy}|={expected} (nondegenerate witness)",
        details=(f"certifies_leaf={leaf_id}",) if leaf_id is not None else (),
    )


def _inversion_formula_check(problem: Problem, lines: tuple[str, ...]):
    given = next((line for line in lines if line.startswith("given: inversion(O,R=")), None)
    if given is None:
        return None

    circle_avoiding = re.search(
        r"inversion\(O,R=([−-]?\d[\d,]*)\), circle C center distance ([−-]?\d[\d,]*) and radius ([−-]?\d[\d,]*)",
        given,
    )
    if circle_avoiding is not None:
        radius, distance, circle_radius = (
            _parse_int(value) for value in circle_avoiding.groups()
        )
        derive = next((line for line in lines if "R^2*r/(d^2-r^2)=" in line), "")
        final = next((line for line in lines if line.startswith("check: final image_circle_radius=")), "")
        expected = (
            Fraction(radius * radius * circle_radius, distance * distance - circle_radius * circle_radius)
            if distance > circle_radius > 0 and radius > 0
            else None
        )
        trace_value = _parse_rhs_fraction(derive)
        final_value = _parse_rhs_fraction(final)
        answer = _answer_fraction(problem)
        errors = []
        if expected is None:
            errors.append("requires R>0 and center_distance>circle_radius>0")
        elif trace_value != expected or final_value != expected or answer != expected:
            errors.append(
                f"derive={trace_value}, final={final_value}, answer={answer}, expected={expected}"
            )
        if errors:
            return refuted_check(id="geometry_inversion_formula", backend="python_exact", kind="exact_inversion_circle_formula", message="inversion circle-radius leaf failed exact recomputation", details=tuple(errors))
        return verified_check(id="geometry_inversion_formula", backend="python_exact", kind="exact_inversion_circle_formula", message=f"recomputed R^2*r/(d^2-r^2)={expected}")

    parsed = _parse_inversion_given(given)
    derive = next((line for line in lines if line.startswith("derive_property: equation=") and "R^2/(2d)=" in line), None)
    final = next((line for line in lines if line.startswith("check: final image_")), None)
    if parsed is None or derive is None or final is None:
        return unknown_check(
            id="geometry_inversion_formula",
            backend="python_exact",
            kind="exact_inversion_formula",
            message="could not parse inversion R,d formula from trace",
        )

    family, radius, distance = parsed
    expected = Fraction(radius * radius, 2 * distance) if distance else None
    trace_value = _parse_rhs_fraction(derive)
    final_value = _parse_rhs_fraction(final)
    answer = _answer_fraction(problem)

    errors: list[str] = []
    if radius <= 0:
        errors.append(f"inversion radius must be positive, got {radius}")
    if distance <= 0:
        errors.append(f"inversion distance must be positive, got {distance}")
    if family == "line_to_circle" and not any("O notin line(l)" in line for line in lines):
        errors.append("line-to-circle trace must state O notin line(l)")
    if family == "circle_through_center_to_line" and not any("O in circle" in line for line in lines):
        errors.append("circle-through-center trace must state O lies on the source circle")
    if expected is not None and trace_value != expected:
        errors.append(f"derive_property value={trace_value}, expected {expected}")
    if expected is not None and final_value != expected:
        errors.append(f"final check value={final_value}, expected {expected}")
    if expected is not None and answer != expected:
        errors.append(f"answer={problem.answer!r}, expected {expected}")

    if errors:
        return refuted_check(
            id="geometry_inversion_formula",
            backend="python_exact",
            kind="exact_inversion_formula",
            message="inversion R^2/(2d) leaf failed exact recomputation",
            details=tuple(errors),
        )
    return verified_check(
        id="geometry_inversion_formula",
        backend="python_exact",
        kind="exact_inversion_formula",
        message=f"recomputed inversion image value R^2/(2d)={radius}^2/(2*{distance})={expected}",
        details=(
            *_certified_leaf_details(
                _matching_lemma_leaf(lines, ("inversion",))
            ),
            family,
        ),
    )


def _parse_inversion_given(line: str) -> tuple[str, int, int] | None:
    line_match = re.search(
        r"inversion\(O,R=([−-]?\d[\d,]*)\), line l with dist\(O,l\)=([−-]?\d[\d,]*)",
        line,
    )
    if line_match is not None:
        return "line_to_circle", _parse_int(line_match.group(1)), _parse_int(line_match.group(2))

    circle_match = re.search(
        r"inversion\(O,R=([−-]?\d[\d,]*)\), circle C with O in C and center distance ([−-]?\d[\d,]*)",
        line,
    )
    if circle_match is not None:
        return (
            "circle_through_center_to_line",
            _parse_int(circle_match.group(1)),
            _parse_int(circle_match.group(2)),
        )
    return None


def _parse_rhs_fraction(line: str) -> Fraction | None:
    _, _, rhs = line.rpartition("=")
    if not rhs:
        return None
    try:
        return _parse_fraction(rhs)
    except ValueError:
        return None
