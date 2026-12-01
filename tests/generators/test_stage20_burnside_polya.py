import random
import re

import olympiad_data.generators  # noqa: F401
from olympiad_data.certification import CertificationLevel, build_certification_report
from olympiad_data.generators.registry import GeneratorRegistry


def _surface(problem) -> str:
    return "\n".join([problem.question_template, problem.answer, *(step.content for step in problem.steps)])


def _rotation_entries(surface: str, field: str) -> tuple[int, list[str]]:
    length_match = re.search(r"length=(\d+)", surface)
    ledger_match = re.search(rf"{field}=\[([^\]]+)\]", surface)

    assert length_match, surface
    assert ledger_match, surface
    return int(length_match.group(1)), ledger_match.group(1).split(";")


def test_stage20_burnside_and_polya_orbits_certify_c2():
    for stage in ("20.2", "20.3"):
        name = GeneratorRegistry.for_stage(stage, instantiate=False)[0]
        generator = GeneratorRegistry.get(name)
        for seed in range(20):
            problem = generator.generate(_rng=random.Random(seed))
            report = build_certification_report(problem, policy="olympiad_certified")

            assert report.accepted, (stage, seed, report.checks)
            assert report.achieved_level is CertificationLevel.C2_PROOF_LEAF
            assert any(
                check.kind == "combinatorics_exact_count"
                and "cycle_orbit_colorings" in check.message
                for check in report.checks
            )


def test_stage20_2_burnside_fixed_point_ledger_is_complete():
    generator = GeneratorRegistry.get("burnside_fixed_point_20_2")

    for seed in range(50):
        problem = generator.generate(_rng=random.Random(seed))
        surface = _surface(problem)
        length, entries = _rotation_entries(surface, "fixed")

        assert len(entries) == length
        assert entries == [entry for entry in entries if re.fullmatch(r"r\d+:\d[\d,]*", entry)]
        assert "avg=(" in surface
        assert f")/{length}={problem.answer}" in surface


def test_stage20_3_polya_lite_exposes_rotation_power_sum():
    generator = GeneratorRegistry.get("polya_lite_color_orbits_20_3")

    for seed in range(50):
        problem = generator.generate(_rng=random.Random(seed))
        surface = _surface(problem)
        length, entries = _rotation_entries(surface, "rotation_fixed")

        assert len(entries) == length
        assert entries == [entry for entry in entries if re.fullmatch(r"r\d+:\d[\d,]*", entry)]
        assert "divisors={" in surface
        assert "orbit_count=(" in surface
        assert f")/{length}={problem.answer}" in surface
