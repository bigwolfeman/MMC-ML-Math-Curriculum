from __future__ import annotations

import random
import re
from fractions import Fraction

import olympiad_data.generators  # noqa: F401
from olympiad_data.core.types import Domain
from olympiad_data.curriculum.stages import get_stage_config, get_substages
from olympiad_data.generators.geometry import radian_bridge
from olympiad_data.generators.registry import GeneratorRegistry
from olympiad_data.language import PHRASE_BANKS, WordSpinner


DECIMAL_RE = re.compile(r"\d+\.\d+")
# strict=True raises on any slot missing from the phrase banks, so this doubles
# as a guard against an unregistered/misspelled question slot.
_STRICT_SPINNER = WordSpinner(PHRASE_BANKS, seed=63, strict=True)

EXPECTED = {
    "63.1": (radian_bridge.RadianConversionGenerator, "radian_conversion_63_1"),
    "63.2": (radian_bridge.CoterminalRadianGenerator, "coterminal_radians_63_2"),
    "63.3": (radian_bridge.ArcLengthRadianGenerator, "arc_length_radians_63_3"),
    "63.4": (radian_bridge.SectorAreaRadianGenerator, "sector_area_radians_63_4"),
    "63.5": (radian_bridge.UnitCircleExactGenerator, "unit_circle_exact_63_5"),
    "63.6": (radian_bridge.ReferenceAngleSignGenerator, "reference_angle_sign_63_6"),
    "63.7": (radian_bridge.AngularVelocityGenerator, "angular_velocity_63_7"),
}


def _surface(problem) -> str:
    return "\n".join([problem.question_template, problem.answer, *(step.content for step in problem.steps)])


def test_stage63_configs_and_generators_are_active():
    assert get_stage_config(63).name == "Radian-Native Geometry Bridge"
    assert get_substages(63) == list(EXPECTED.keys())

    for stage, (_cls, name) in EXPECTED.items():
        assert GeneratorRegistry.for_stage(stage, instantiate=False) == [name]
        assert GeneratorRegistry.get(name).stage == stage


def test_stage63_metadata_trace_shape_and_no_decimal_surfaces():
    for stage, (cls, _name) in EXPECTED.items():
        config = get_stage_config(stage)
        generator = cls()
        for index, problem_type in enumerate(generator.problem_types):
            problem = generator.generate(problem_type=problem_type, _rng=random.Random(63000 + index))
            surface = _surface(problem)

            assert problem.stage == stage
            assert problem.domain is Domain.GEOMETRY
            assert problem.difficulty == 1.0
            assert problem.problem_type == problem_type
            assert problem.symbolic_answer == problem.answer
            assert config.min_steps <= len(problem.steps) <= config.max_steps
            assert all(step.content.startswith("$") and step.content.endswith("$") for step in problem.steps)
            # Band 63 renders its own question verbs, so NOTHING it emits may
            # carry a spin slot: `question_template` is read verbatim by every
            # consumer that does not run the spinner (sample dumps, audits).
            assert "{{" not in surface and "}}" not in surface, surface
            spun_question = _STRICT_SPINNER.spin(problem.question_template)
            assert spun_question == problem.question_template
            assert "TODO" not in surface
            assert "placeholder" not in surface.lower()
            assert not DECIMAL_RE.search(surface), surface


def test_stage63_selected_cases_are_exact_symbolically_correct():
    """Recompute every answer from the QUESTION, in plain Python.

    This replaces ten pinned literals driven by a stub ``IndexRng``. Those
    literals asserted "seed 7 still yields π/3" -- a statement about the RNG
    call order, not about the mathematics, and one that goes stale the moment a
    draw is widened (which is exactly what happened on 2026-07-25, when the
    canned 3-tuple angle pools were replaced by a real aπ/b ladder). Parsing
    the numbers back out of the question and re-deriving the answer is the
    assertion that was intended all along, and unlike a pinned literal it
    fails when the arithmetic is wrong.
    """
    for seed in range(300):
        _assert_conversion(radian_bridge.RadianConversionGenerator(), seed)
        _assert_coterminal(radian_bridge.CoterminalRadianGenerator(), seed)
        _assert_arc_and_sector(seed)
        _assert_unit_circle(radian_bridge.UnitCircleExactGenerator(), seed)
        _assert_reference_angle(radian_bridge.ReferenceAngleSignGenerator(), seed)
        _assert_angular_velocity(radian_bridge.AngularVelocityGenerator(), seed)


_ANGLE = r"(−?[\d,]*π(?:/\d+)?|0)"
_PI_RE = re.compile(r"(−?)([\d,]*)π(?:/([\d,]+))?")


def _parse_pi(text: str) -> Fraction:
    """`−11π/6` -> Fraction(-11, 6); `0` -> Fraction(0)."""
    if text.strip() == "0":
        return Fraction(0)
    match = _PI_RE.fullmatch(text.strip())
    assert match, text
    sign = -1 if match.group(1) else 1
    numerator = int(match.group(2).replace(",", "")) if match.group(2) else 1
    denominator = int(match.group(3).replace(",", "")) if match.group(3) else 1
    return Fraction(sign * numerator, denominator)


def _parse_int(text: str) -> int:
    return int(text.replace("−", "-").replace(",", ""))


def _parse_frac(text: str) -> Fraction:
    return Fraction(text.replace("−", "-").replace(",", ""))


def _assert_conversion(generator, seed: int) -> None:
    problem = generator.generate(problem_type="degree_to_radian", _rng=random.Random(seed))
    degrees = _parse_int(re.search(r"\$(−?[\d,]+)°\$", problem.question_template).group(1))
    assert _parse_pi(problem.answer) == Fraction(degrees, 180), problem.question_template

    problem = generator.generate(problem_type="radian_to_degree", _rng=random.Random(seed))
    radians = _parse_pi(re.search(rf"\$(?:t=)?{_ANGLE}\$", problem.question_template).group(1))
    assert problem.answer.endswith("°")
    assert _parse_int(problem.answer[:-1]) == radians * 180


def _assert_coterminal(generator, seed: int) -> None:
    for problem_type in generator.problem_types:
        problem = generator.generate(problem_type=problem_type, _rng=random.Random(seed))
        theta = _parse_pi(re.search(rf"t={_ANGLE}\$", problem.question_template).group(1))
        expected = theta - 2 * (theta / 2).__floor__()
        assert _parse_pi(problem.answer) == expected, problem.question_template
        assert 0 <= expected < 2


def _assert_arc_and_sector(seed: int) -> None:
    arc = radian_bridge.ArcLengthRadianGenerator()
    for problem_type in arc.problem_types:
        problem = arc.generate(problem_type=problem_type, _rng=random.Random(seed))
        radius = _parse_int(re.search(r"r=([\d,]+)\$", problem.question_template).group(1))
        theta = _parse_pi(re.search(rf"t={_ANGLE}\$", problem.question_template).group(1))
        assert _parse_pi(problem.answer) == radius * theta, problem.question_template

    sector = radian_bridge.SectorAreaRadianGenerator()
    for problem_type in sector.problem_types:
        problem = sector.generate(problem_type=problem_type, _rng=random.Random(seed))
        radius = _parse_int(re.search(r"r=([\d,]+)\$", problem.question_template).group(1))
        theta = _parse_pi(re.search(rf"t={_ANGLE}\$", problem.question_template).group(1))
        assert _parse_pi(problem.answer) == Fraction(radius * radius, 2) * theta, problem.question_template


# cos/sin of the reference angle, as exact strings, keyed by |reference|·π.
_EXACT_REFERENCE = {
    Fraction(0): ("1", "0"),
    Fraction(1, 6): ("√3/2", "1/2"),
    Fraction(1, 4): ("√2/2", "√2/2"),
    Fraction(1, 3): ("1/2", "√3/2"),
    Fraction(1, 2): ("0", "1"),
}


def _expected_position(theta: Fraction) -> tuple[Fraction, str, str]:
    """Reference angle and the exact (cos,sin) strings for any special angle."""
    u = theta - 2 * (theta / 2).__floor__()
    doubled = 2 * u
    if doubled.denominator == 1:  # on an axis
        index = int(doubled) % 4
        cosine = ["1", "0", "−1", "0"][index]
        sine = ["0", "1", "0", "−1"][index]
        return Fraction(index % 2, 2), cosine, sine
    quadrant = int(doubled) + 1
    reference = {1: u, 2: 1 - u, 3: u - 1, 4: 2 - u}[quadrant]
    cosine, sine = _EXACT_REFERENCE[reference]
    if quadrant in (2, 3):
        cosine = "−" + cosine
    if quadrant in (3, 4):
        sine = "−" + sine
    return reference, cosine, sine


def _assert_unit_circle(generator, seed: int) -> None:
    for problem_type in generator.problem_types:
        problem = generator.generate(problem_type=problem_type, _rng=random.Random(seed))
        theta = _parse_pi(re.search(rf"t={_ANGLE}\$", problem.question_template).group(1))
        reference, cosine, sine = _expected_position(theta)
        if problem_type == "tangent_exact":
            if cosine == "0":
                assert problem.answer == "undefined", problem.question_template
            else:
                negative = (cosine.startswith("−")) != (sine.startswith("−"))
                magnitude = {
                    Fraction(0): "0",
                    Fraction(1, 6): "√3/3",
                    Fraction(1, 4): "1",
                    Fraction(1, 3): "√3",
                }[reference]
                expected = magnitude if magnitude == "0" or not negative else "−" + magnitude
                assert problem.answer == expected, (problem.question_template, problem.answer)
        else:
            assert problem.answer == f"({cosine},{sine})", (problem.question_template, problem.answer)


def _assert_reference_angle(generator, seed: int) -> None:
    for problem_type in generator.problem_types:
        problem = generator.generate(problem_type=problem_type, _rng=random.Random(seed))
        theta = _parse_pi(re.search(rf"t={_ANGLE}\$", problem.question_template).group(1))
        u = theta - 2 * (theta / 2).__floor__()
        doubled = 2 * u
        if doubled.denominator == 1:
            index = int(doubled) % 4
            reference = Fraction(index % 2, 2)
            signs = ["(+ 0)", "(0 +)", "(− 0)", "(0 −)"][index]
        else:
            quadrant = int(doubled) + 1
            reference = {1: u, 2: 1 - u, 3: u - 1, 4: 2 - u}[quadrant]
            signs = {1: "(+ +)", 2: "(− +)", 3: "(− −)", 4: "(+ −)"}[quadrant]
        angle_text, sign_text = problem.answer.split("; ")
        assert _parse_pi(angle_text) == reference, (problem.question_template, problem.answer)
        assert sign_text == signs, (problem.question_template, problem.answer)
        assert 0 <= reference <= Fraction(1, 2)


def _assert_angular_velocity(generator, seed: int) -> None:
    problem = generator.generate(problem_type="angular_velocity_exact", _rng=random.Random(seed))
    angle = _parse_pi(re.search(rf"x={_ANGLE}\$", problem.question_template).group(1))
    time = _parse_int(re.search(r"t=([\d,]+)\$", problem.question_template).group(1))
    assert _parse_pi(problem.answer) == angle / time, problem.question_template

    problem = generator.generate(problem_type="angle_from_omega", _rng=random.Random(seed))
    omega = _parse_pi(re.search(rf"w={_ANGLE}\$", problem.question_template).group(1))
    time = _parse_int(re.search(r"t=([\d,]+)\$", problem.question_template).group(1))
    assert _parse_pi(problem.answer) == omega * time, problem.question_template

    problem = generator.generate(problem_type="time_from_angle", _rng=random.Random(seed))
    angle = _parse_pi(re.search(rf"x={_ANGLE}\$", problem.question_template).group(1))
    omega = _parse_pi(re.search(rf"w={_ANGLE}\$", problem.question_template).group(1))
    assert _parse_frac(problem.answer) == angle / omega, problem.question_template


def test_stage63_questions_carry_no_spin_slots_and_stay_varied():
    """Regression: band 63 leaked literal ``{{FIND_QUERY}}``/``{{CONVERT_QUERY}}``.

    The verb is now drawn inside the generator, so the raw ``question_template``
    must already be final text. Guards both halves of the fix: no unexpanded
    marker survives, and the surface did not collapse to one fixed wording.
    """
    for stage, (_cls, name) in EXPECTED.items():
        generator = GeneratorRegistry.get(name)
        questions = [
            generator.generate(_rng=random.Random(seed)).question_template
            for seed in range(7000, 7050)
        ]
        for question in questions:
            assert "{{" not in question and "}}" not in question, (stage, question)
        # 50 samples of a stage must not render as a handful of frozen strings.
        assert len(set(questions)) >= 20, (stage, len(set(questions)))
        # ...and the verb itself must vary, not just the embedded numbers.
        first_words = {question.split(" ", 1)[0] for question in questions}
        assert len(first_words) >= 3, (stage, first_words)


def test_stage63_edge_angles_surface_across_curated_cases():
    surfaces = []
    for cls, _name in EXPECTED.values():
        generator = cls()
        for problem_type in generator.problem_types:
            for seed in range(40):
                surfaces.append(_surface(generator.generate(problem_type=problem_type, _rng=random.Random(seed))))
    joined = "\n".join(surfaces)

    for token in ("0", "π/6", "π/4", "π/3", "π/2", "π", "3π/2", "2π"):
        assert token in joined
    assert "−π/6" in joined or "−3π/4" in joined
    assert "[0,2π)" in joined
    assert "√2/2" in joined
    assert "√3/2" in joined
