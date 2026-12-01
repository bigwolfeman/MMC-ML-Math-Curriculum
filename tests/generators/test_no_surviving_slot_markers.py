"""A `{{SLOT}}` marker must never survive spinning into the corpus.

The check that did not exist. `WordSpinner` substitutes a marker only when the
slot name is a key of `PHRASE_BANKS`; an UNREGISTERED name is counted in
`_missing_count` and then **left in the string verbatim** -- it is not stripped.
`WordSpinner(strict=True)` would raise, but the training path constructs it
non-strict (`datasets/synthetic.py`), so nothing ever failed loudly.

That is how `{{SOLVE}}` shipped as literal question text on stages 5.6, 6.9,
6.10 and 6.11 -- 100% of draws on all four, for as long as those stages have
existed. The bank is named `SOLVE_QUERY`; the call sites emitted `{{SOLVE}}`.
Two costs, the second larger than the first: four junk tokens at the head of
every question, and the spin mechanism silently doing NOTHING on those stages,
which is why they were 4 of only 10 stages in the whole curriculum with exactly
one distinct question frame.

Every prior audit missed it because they all read `Problem.question_template`,
which legitimately still contains `{{SLOT}}` markers -- so a *surviving* marker
was indistinguishable from an *unspun* one. This gate reads the SPUN text.
"""
from __future__ import annotations

import random
import re
from pathlib import Path

import pytest

import olympiad_data.generators  # noqa: F401  registers every generator
from olympiad_data.curriculum.stages import SUBSTAGE_CONFIGS
from olympiad_data.generators.registry import GeneratorRegistry
from olympiad_data.language.banks import PHRASE_BANKS
from olympiad_data.language.spinner import WordSpinner

# The training path builds the spinner from this exact object
# (`datasets/synthetic.py`, `rl/source.py`), so spinning with it here is the
# faithful reproduction rather than an approximation.
SPINNER = WordSpinner(PHRASE_BANKS)

MARKER = re.compile(r"\{\{([A-Za-z_0-9]+)\}\}")

# Draws per generator. The defect is deterministic per call site -- a generator
# either emits an unregistered slot or it does not -- so a handful of draws is
# decisive, and the whole sweep over ~1,270 generators costs well under a second.
DRAWS = 5

# `-2` is the sentinel stage for generators that are registered but deliberately
# not wired into the curriculum. `test_quarantined_generators_are_unreachable`
# below is what gives this exclusion its teeth: wiring one of these into a
# substage config fails the suite, so a generator cannot quietly graduate out of
# quarantine while still emitting a broken slot.
QUARANTINE_STAGE = -2


def _reachable_generator_names() -> list[str]:
    names = []
    for name in sorted(GeneratorRegistry._generators):
        try:
            generator = GeneratorRegistry.get(name)
        except Exception:  # pragma: no cover - construction failures are a different test's job
            continue
        if getattr(generator, "stage", None) != QUARANTINE_STAGE:
            names.append(name)
    return names


REACHABLE = _reachable_generator_names()


def test_the_sweep_actually_covers_the_curriculum() -> None:
    """Guard against the sweep silently shrinking to nothing.

    If a refactor breaks generator construction or the stage property, the
    parametrised test below would pass vacuously on an empty list. This is the
    tripwire for that.
    """
    assert len(REACHABLE) > 1000, (
        f"only {len(REACHABLE)} reachable generators found; the sweep below is "
        f"supposed to cover the whole curriculum and has evidently lost most of it"
    )


@pytest.mark.parametrize("name", REACHABLE)
def test_no_slot_marker_survives_spinning(name: str) -> None:
    """Neither the question nor any trace step may contain `{{NAME}}` after spinning."""
    generator = GeneratorRegistry.get(name)
    for seed in range(DRAWS):
        try:
            problem = generator.generate(_rng=random.Random(seed))
        except TypeError:
            pytest.skip(f"{name} does not accept the training-mode _rng call")
        spun = SPINNER.spin_problem(problem)

        found = MARKER.findall(spun.question or "")
        assert not found, (
            f"{name} (stage {problem.stage}) ships literal slot markers in its "
            f"QUESTION: {sorted(set(found))}. The name is not a key of "
            f"PHRASE_BANKS, so the spinner left it in the string verbatim and it "
            f"reaches training data as junk tokens. Point the call site at a "
            f"registered bank -- do not register an alias, that makes the bank "
            f"surface ambiguous.\n  {spun.question!r}"
        )

        for step in spun.steps:
            in_step = MARKER.findall(step.content or "")
            assert not in_step, (
                f"{name} (stage {problem.stage}) ships literal slot markers in a "
                f"TRACE STEP: {sorted(set(in_step))}. Traces are canonical symbolic "
                f"DSL and must not be spun at all.\n  {step.content!r}"
            )


def _quarantined_names() -> set[str]:
    names = set()
    for name in sorted(GeneratorRegistry._generators):
        try:
            generator = GeneratorRegistry.get(name)
        except Exception:  # pragma: no cover
            continue
        if getattr(generator, "stage", None) == QUARANTINE_STAGE:
            names.add(name)
    return names


# --------------------------------------------------------------------------
# The `-2` exclusion, gated for real (rewritten 2026-08-01, D-17)
# --------------------------------------------------------------------------
# The previous single test here, `test_quarantined_generators_are_unreachable`,
# was VACUOUS. It read
#
#     getattr(config, "generators", None) or getattr(config, "generator_names",
#             None) or []
#
# off each `SubStageConfig`. That dataclass has NEITHER attribute -- its fields
# are `stage_id`, `parent_stage`, `name`, `description`, `vocab_tier`,
# `allowed_domains`, `min_steps`, `max_steps`, ... and no generator list at all.
# So the loop saw `[]` for all 1,103 substages, `wired` was always `{}`, and the
# assertion could not fire under any mutation whatsoever.
#
# It was also watching the wrong mechanism. Substage configs do not name
# generators; `GeneratorRegistry.for_stage()` resolves them out of `_by_stage`,
# which is populated at REGISTRATION time from each generator's own `stage`
# property. Graduating one means editing `return -2` to a stage id.
#
# That creates a trap for the obvious rewrite, and it is worth stating because
# it is why the replacement is three tests instead of one: **you cannot catch a
# graduation by asking "is any quarantined generator reachable?"**, because the
# moment `stage` stops being `-2` the generator leaves the quarantined set. The
# predicate that defines the set is the same predicate that would flag it. The
# check is structurally incapable of failing.
#
# What actually holds the line:
#   1. the roster is PINNED by name, so any graduation/addition trips it;
#   2. the registry index agrees with the `stage` property, so a generator
#      cannot be `-2` to the sweep and reachable to the trainer at once;
#   3. the sweep's exclusion is EXACTLY the sentinel -- no third category can
#      quietly escape being swept.

QUARANTINE_ROSTER = frozenset({
    "addition_1digit", "addition_6digit", "addition_single_digit", "angle_sum",
    "basic_counting", "basic_probability", "binomial_expansion_8f", "combination",
    "combinations_repetition_8i", "complementary_supplementary",
    "complex_basic_10n", "complex_divide_10p", "complex_multiply_10o",
    "derangements_8j", "diophantine_linear_7h", "distance_formula",
    "distance_point_line_9j", "divisibility_test", "division_1digit",
    "division_6digit", "division_single_digit", "exponent_basic_10a",
    "exponent_rules_10b", "gcd", "geometry_area", "geometry_perimeter",
    "inclusion_exclusion_8e", "is_prime", "lcm", "logarithm_basic_10e",
    "logarithm_natural_10g", "logarithm_properties_10f", "midpoint_formula",
    "modular_arithmetic", "modular_equation", "multiplication_1digit",
    "multiplication_6digit", "multiplication_single_digit", "pascals_triangle_8g",
    "permutation", "prime_factorization", "pythagorean_theorem",
    "pythagorean_triples_7i", "root_simplify_10d", "root_square_10c",
    "sequence_fibonacci_10j", "series_sigma_10m", "similar_triangles",
    "slope_formula", "stars_and_bars_8h", "subtraction_1digit",
    "subtraction_6digit", "subtraction_single_digit", "surface_area_9i",
    "volume_3d_9h",
})


def test_the_quarantine_roster_is_pinned() -> None:
    """Graduating or adding a quarantined generator must be a deliberate act.

    This is the tripwire the old test could not be. Editing a generator's
    `return -2` to a real stage id removes it from the computed set and fails
    here, which is the point at which someone has to read the paragraph above
    and check the generator's `{{SLOT}}` names before it starts producing
    training data.

    Roster last measured 2026-08-01 at 55 names. It was 64; D-17 deleted nine
    that were superseded by live generators rather than repairing question
    templates nothing trains on -- `circle_area_circumference_9f`,
    `circle_arc_sector_9g`, `line_equations_9k`, `geo_transformation_9l`,
    `circle_equation_9m`, `sequence_arithmetic_10h`, `sequence_geometric_10i`,
    `series_arithmetic_10k`, `series_geometric_10l`. See each module's
    `__doc__` for the supersession evidence.
    """
    actual = _quarantined_names()
    graduated = QUARANTINE_ROSTER - actual
    added = actual - QUARANTINE_ROSTER
    assert not (graduated or added), (
        f"the stage {QUARANTINE_STAGE} roster moved.\n"
        f"  left quarantine (now REACHABLE, so now swept): {sorted(graduated)}\n"
        f"  newly quarantined: {sorted(added)}\n"
        f"Graduating one puts it in front of the trainer. Confirm its "
        f"`{{{{SLOT}}}}` names are keys of PHRASE_BANKS -- the spinner leaves an "
        f"unregistered name in the string verbatim -- then update this roster."
    )


def test_quarantined_generators_are_unreachable() -> None:
    """No `-2` generator may be resolvable from a curriculum stage.

    Catches divergence between the `stage` property (what the sweep above reads)
    and `GeneratorRegistry._by_stage` (what the trainer resolves through). Those
    are populated at different times, and `override=True` re-registration can
    move one without the other -- which would make a generator invisible to the
    sweep and visible to training at the same time.
    """
    quarantined = _quarantined_names()
    assert quarantined, "the quarantine sentinel found nothing -- has the convention changed?"

    reachable = {}
    for substage_id in SUBSTAGE_CONFIGS:
        try:
            resolved = GeneratorRegistry.for_stage(substage_id, instantiate=False)
        except Exception:  # pragma: no cover - a resolver crash is another test's job
            continue
        overlap = quarantined.intersection(resolved)
        if overlap:
            reachable[substage_id] = sorted(overlap)

    assert not reachable, (
        f"stages resolve to quarantined (stage {QUARANTINE_STAGE}) generators: "
        f"{reachable}. Those are excluded from the slot-marker sweep on the "
        f"grounds that they never reach training data -- which this makes false."
    )


SRC_ROOT = str(Path(olympiad_data.generators.__file__).resolve().parent)


def _is_shipped(name: str) -> bool:
    """Defined under `src/olympiad_data/generators/`, i.e. part of the corpus.

    `GeneratorRegistry` is global and permanent, and several RL test modules
    register fixtures into it with a module-level decorator
    (`rl_example_addition`, `rl_fixture_addition`, `rl_leakage_echo_fixture`,
    `rl_leakage_secret_fixture`, `rl_runner_secret_fixture`). Those fire at
    COLLECTION time and never unregister, so from `pytest tests/` onward the
    registry contains five generators that ship in nothing -- and this test
    failed or passed depending on whether tests/rl was collected. Measured at
    8320164: green on `pytest tests/generators`, red on `pytest tests/`.

    Filtering by provenance rather than by an `rl_`-prefix allowlist is the
    point. A name pattern would let a real generator escape the sweep by being
    called the right thing; a file path cannot be spoofed from a test.
    """
    source = GeneratorRegistry.source_file(name)
    return bool(source) and source.startswith(SRC_ROOT)


def test_the_sweep_excludes_only_the_sentinel() -> None:
    """Every SHIPPED generator is either swept or on the sentinel.

    The sweep's exclusion has to be exactly `stage == -2`. If a third category
    appears -- a generator that constructs but has no `stage`, or one the
    registry cannot instantiate -- it silently escapes the slot check without
    being quarantined, and nothing else would notice.
    """
    unaccounted = []
    for name in sorted(GeneratorRegistry._generators):
        if not _is_shipped(name):
            continue
        try:
            GeneratorRegistry.get(name)
        except Exception:
            unaccounted.append((name, "does not construct"))
            continue
        if name not in REACHABLE and name not in QUARANTINE_ROSTER:
            unaccounted.append((name, "neither swept nor quarantined"))

    assert not unaccounted, (
        f"generators escaping the slot-marker sweep without being quarantined: "
        f"{unaccounted}"
    )


def test_every_swept_generator_is_one_this_package_ships() -> None:
    """The provenance filter must not be a hole big enough to hide a stage in.

    If `source_file` ever returned None (or something outside the package) for a
    real generator, `_is_shipped` would quietly excuse it from the sweep above.
    So: every name the sweep DOES cover must resolve into the package, and the
    only names it excuses must be ones no substage resolves to.
    """
    for name in sorted(REACHABLE) + sorted(QUARANTINE_ROSTER):
        assert _is_shipped(name), (
            f"{name} is swept/quarantined but does not resolve to a file under "
            f"{SRC_ROOT}; `source_file` returned "
            f"{GeneratorRegistry.source_file(name)!r}"
        )

    excused = {n for n in GeneratorRegistry._generators if not _is_shipped(n)}
    reachable_from_curriculum = set()
    for substage_id in SUBSTAGE_CONFIGS:
        try:
            reachable_from_curriculum.update(
                GeneratorRegistry.for_stage(substage_id, instantiate=False)
            )
        except Exception:  # pragma: no cover - resolver crashes are another test
            continue
    leaked = excused & reachable_from_curriculum
    assert not leaked, (
        f"generators excused from the sweep as non-shipped are nevertheless "
        f"reachable from the curriculum: {sorted(leaked)}"
    )
