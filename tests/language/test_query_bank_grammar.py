"""Regression test for the query-phrase-bank grammar defect.

Background (see language/banks/queries.py and language/spinner.py):

The shared phrase banks in ``language/banks/queries.py`` (``FIND_QUERY``,
``GEOMETRY_FIND_QUERY``, ``GEOMETRY_DETERMINE_QUERY``,
``GEOMETRY_RECOVER_QUERY``, ``CONVERT_QUERY``, ...) are not written with
knowledge of *where* a generator will splice the ``{{SLOT}}`` marker into its
question text. Some generators splice sentence-initially
(``"{{FIND_QUERY}} the area..."``) and others splice mid-clause after a
comma (``"If $x=5$, {{FIND_QUERY}} the area..."``). A bank stored in one
fixed case can only be grammatically correct at one of those positions:

* ``FIND_QUERY`` / ``GEOMETRY_FIND_QUERY`` / ``GEOMETRY_DETERMINE_QUERY``
  are capitalized ("Find", "Determine", ...) but real generators
  (``geometry/triangles.py`` ``SimilarTrianglesGenerator``,
  ``geometry/angles.py``, ``geometry/foundations_strategy.py``,
  ``geometry/circle_strategy.py``, ``geometry/synthesis_strategy.py`` -
  stages 9.1-9.9, 10.1-10.9, 11.1-11.15) splice them mid-clause after a
  comma, producing a capital letter mid-sentence
  ("...∠A=63°, Find ∠B." / "If $AB=9$, ..., Find the length of $EF$.").
* ``GEOMETRY_RECOVER_QUERY`` is lowercase ("recover", "find", ...) but the
  same generator families also splice it sentence-initially after a period,
  producing a lowercase sentence start ("...hypotenuse is $61√2$. recover a
  leg.").
* ``CONVERT_QUERY`` mixed bare verbs ("Convert") with self-contained
  verb+preposition phrases ("Turn into", "Represent as", "Show as",
  "Express as"), while every real call site (``fractions/convert.py``,
  ``fractions/advanced_v2.py``) appends its own "to a decimal"/"to a
  fraction" suffix -- a self-contained entry collides with the call site's
  own preposition ("Turn into $x$ to a decimal?").

The fix has two parts:
1. ``WordSpinner`` (``language/spinner.py``, ``_position_aware_variant``)
   now overrides the first letter's case of every substituted phrase to
   match where it actually lands: capitalized at sentence-initial position
   (start of string or right after ``. ! ? :``), lowercased everywhere else
   (mid-clause). This is the single choke point every ``{{SLOT}}``
   substitution passes through in both live spin paths
   (``spin_problem`` -> ``spin`` -> ``spin_detailed``, and
   ``spin_problem_deterministic``, which is what ``ShardManager`` actually
   uses at training time), so no per-generator or per-bank-entry casing
   convention can reintroduce the bug.
2. ``CONVERT_QUERY`` was pruned to bare, preposition-free verbs only, since
   every real call site supplies its own trailing preposition.

These tests exercise the SPUN output (post word-spinning), not just the
unspun ``question_template`` -- an earlier, unrelated diagnosis of a related
bug was wrong precisely because it only inspected the unspun template, and
word-spinning happens at training time via ``datasets/synthetic.py`` and
``datasets/shard_manager.py``.
"""
from __future__ import annotations

import random
import re

import olympiad_data.generators  # noqa: F401 -- populates GeneratorRegistry
from olympiad_data.generators.registry import GeneratorRegistry
from olympiad_data.language import PHRASE_BANKS, WordSpinner
from olympiad_data.language.banks.queries import QUERY_BANKS, CONVERT_QUERY

SLOT_PATTERN = re.compile(r"\{\{(\w+)\}\}")
SENTENCE_END_CHARS = ".!?:"

# Generators known (from a full-registry survey) to splice a QUERY_BANKS
# slot mid-clause and/or sentence-initially in the same template family.
# Kept as an explicit list (rather than re-discovering it every test run)
# so the test documents exactly which stages were audited; the broad sweep
# below still covers the full registry as a safety net.
KNOWN_AFFECTED_GENERATORS = [
    # Legacy capitalized-mid-clause FIND_QUERY bug.
    "similar_triangles",
    # Stage 9 (Euclidean geometry foundations): GEOMETRY_FIND_QUERY /
    # GEOMETRY_DETERMINE_QUERY / GEOMETRY_RECOVER_QUERY mixed positions.
    "angle_chase_triangle_9_1",
    "parallel_angle_chase_9_2",
    "isosceles_angle_chase_9_3",
    "right_triangle_altitude_9_4",
    "similar_triangle_ratio_9_5",
    "area_ratio_common_height_9_6",
    "special_right_triangle_9_7",
    "heron_exact_area_9_8",
    "angle_bisector_theorem_9_9",
    # Stage 10 (circle geometry strategy).
    "inscribed_angle_10_1",
    "cyclic_quadrilateral_10_2",
    "tangent_chord_angle_10_3",
    "chord_intersection_power_10_4",
    "secant_tangent_power_10_5",
    "tangent_lengths_equal_10_6",
    "radical_axis_power_10_7",
    "external_secant_tangent_angle_10_8",
    "line_circle_strategy_10_9",
    "radian_native_bridge_10_10",
    # Stage 11 (geometry synthesis / coordinate bridge).
    "ceva_ratio_11_1",
    "menelaus_ratio_11_2",
    "centroid_median_ratio_11_3",
    "affine_section_ratio_11_5",
    "shoelace_area_11_7",
    "ptolemy_cyclic_11_8",
    "stewart_median_11_9",
    "inversion_power_11_12",
    # CONVERT_QUERY doubled/mismatched preposition (both problem_type
    # branches live on this one registered generator).
    "fraction_to_decimal",
]


def _registered_generator_names() -> list[str]:
    return sorted(GeneratorRegistry._generators.keys())


def _generate_many(name: str, *, difficulties=(0.1, 0.4, 0.7, 1.0), n_per=5):
    """Generate several problems for a registered generator, tolerating
    generators whose generate() doesn't accept every kwarg."""
    gen = GeneratorRegistry.get(name)
    problems = []
    for d in difficulties:
        for _ in range(n_per):
            try:
                problems.append(gen.generate(difficulty=d))
            except Exception:
                continue
    return problems


def _static_expects_capital(template: str, slot_start: int) -> bool:
    """Whether the marker at slot_start is, per the STATIC template text
    preceding it, sentence-initial (True) or mid-clause (False).

    This mirrors exactly what ``_position_aware_variant`` sees at runtime:
    virtually every real template has at most one query-bank slot, so the
    text preceding it is plain literal text unaffected by substitution.
    """
    before = template[:slot_start].rstrip()
    return before == "" or before[-1] in SENTENCE_END_CHARS


def _slot_positions(template: str):
    for m in SLOT_PATTERN.finditer(template):
        if m.group(1) in QUERY_BANKS:
            yield m


def test_full_registry_query_bank_splices_have_position_correct_casing():
    """Broad sweep: for every registered generator whose question_template
    uses a QUERY_BANKS slot, the SPUN replacement's case must match its
    splice position (capitalized iff sentence-initial)."""
    spinner = WordSpinner(PHRASE_BANKS, seed=20260725)
    violations = []
    checked = 0

    for name in _registered_generator_names():
        try:
            gen = GeneratorRegistry.get(name)
        except Exception:
            continue
        for difficulty in (0.2, 0.6, 1.0):
            for _ in range(4):
                try:
                    problem = gen.generate(difficulty=difficulty)
                except Exception:
                    continue
                template = getattr(problem, "question_template", None)
                if not template:
                    continue
                positions = list(_slot_positions(template))
                if not positions:
                    continue
                result = spinner.spin_detailed(template)
                for m in positions:
                    slot = m.group(1)
                    expect_capital = _static_expects_capital(template, m.start())
                    chosen = result.replacements.get(slot)
                    if not chosen or not chosen[0].isalpha():
                        continue
                    checked += 1
                    is_capital = chosen[0].isupper()
                    if is_capital != expect_capital:
                        violations.append(
                            (name, problem.stage, slot, expect_capital, chosen, template)
                        )

    assert checked > 50, f"sanity check: too few splices exercised ({checked})"
    if violations:
        detail = "\n".join(
            f"  [{name} / stage {stage}] slot={slot} expected_capital={expect} "
            f"got={chosen!r}\n      template={template!r}"
            for name, stage, slot, expect, chosen, template in violations[:25]
        )
        raise AssertionError(
            f"{len(violations)} position/casing violations "
            f"(showing up to 25):\n{detail}"
        )


def test_known_affected_stages_produce_grammatical_spun_questions():
    """Targeted check against the specific generators identified in the
    survey as splicing QUERY_BANKS slots at mixed positions. Uses BOTH live
    spin paths (spin_problem -> spin_detailed, and the deterministic path
    ShardManager actually uses) since they are independent code paths."""
    spinner = WordSpinner(PHRASE_BANKS, seed=1234)
    violations = []

    for name in KNOWN_AFFECTED_GENERATORS:
        try:
            problems = _generate_many(name)
        except Exception as exc:  # generator not registered under this name
            raise AssertionError(f"could not generate for {name!r}: {exc}")
        assert problems, f"no problems generated for {name!r}"

        for problem in problems:
            template = problem.question_template
            positions = list(_slot_positions(template))
            if not positions:
                continue

            # Path 1: spin_problem's underlying spin_detailed (mutable-usage
            # diversity path).
            detailed = spinner.spin_detailed(template)
            # Path 2: the deterministic path ShardManager uses for real
            # shard generation / resume.
            det_text = spinner.spin_problem_deterministic(problem, seed=99).question

            for text, path_name in ((detailed.text, "spin_detailed"), (det_text, "deterministic")):
                if "  " in text:
                    violations.append((name, problem.stage, path_name, "double-whitespace", text))
                # No capital letter immediately after a comma/semicolon in
                # plain (non-math) text.
                plain = re.sub(r"\$[^$]*\$", "§", text)
                for m in re.finditer(r"[,;]\s+([A-Z][a-z])", plain):
                    violations.append(
                        (name, problem.stage, path_name, f"capital-after-comma: {m.group(0)!r}", text)
                    )

    if violations:
        detail = "\n".join(
            f"  [{name} / stage {stage} / {path}] {kind}\n      text={text!r}"
            for name, stage, path, kind, text in violations[:25]
        )
        raise AssertionError(f"{len(violations)} violations (showing up to 25):\n{detail}")


def test_convert_query_bank_has_no_baked_in_preposition():
    """CONVERT_QUERY entries must be bare, preposition-free verbs: every
    real call site (fractions/convert.py, fractions/advanced_v2.py) appends
    its own trailing "to a decimal"/"to a fraction" preposition+target, so
    an entry that embeds its own preposition/complement ("Turn into",
    "Represent as", "Show as", "Express as") collides with it and renders a
    doubled/contradictory preposition. This is checked at the bank level
    (not just against today's call sites) so the guarantee holds for any
    future call site using the same "bare verb + own target" convention."""
    banned_trailing_words = {"into", "as", "to", "onto", "unto"}
    offenders = [
        entry
        for entry in CONVERT_QUERY
        if entry.split()[-1].lower() in banned_trailing_words
    ]
    assert not offenders, (
        f"CONVERT_QUERY contains entries with a baked-in preposition, which "
        f"collides with call sites' own trailing preposition: {offenders}"
    )


def test_convert_query_real_call_sites_render_without_doubled_preposition():
    """End-to-end: spin the real fraction<->decimal conversion generators
    many times and confirm no doubled/mismatched preposition appears in the
    SPUN question."""
    spinner = WordSpinner(PHRASE_BANKS, seed=777)
    doubled_pattern = re.compile(
        r"\b(into|as)\b(?:(?![.!?]|\b\1\b).){0,25}?\b\1\b", re.IGNORECASE
    )
    gen = GeneratorRegistry.get("fraction_to_decimal")
    for problem_type in ("fraction_to_decimal", "decimal_to_fraction"):
        for _ in range(30):
            problem = gen.generate(problem_type=problem_type, difficulty=random.random())
            spun = spinner.spin_problem(problem)
            hit = doubled_pattern.search(spun.question)
            assert hit is None, (
                f"{problem_type}: doubled/mismatched preposition "
                f"{hit.group(0)!r} in {spun.question!r}"
            )
