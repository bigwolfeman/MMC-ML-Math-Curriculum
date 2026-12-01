"""A rendered ``{...}`` must be a SET, in every stage-38/39/40 trace line.

Three generators fed a raw multiset into ``_set`` and printed the repeats:

    eval: 7·j mod 49∈{0,0,0,0,0,0,0,7,7,7,7,7,7,7,14,...,42,42} ∌1   (40.11)
    eval: 3·j mod 15∈{0,0,0,3,3,3,6,6,6,9,9,9,12,12,12} ∌1           (39.6)
    eval: row 1: T[1][·]={1,1,2,3}                                    (38.2-38.6)

The image of j ↦ k·j mod n repeats every element gcd(k,n) times, so Z_49 printed
49 entries for a 7-element image and Z_55 printed 55 for an 11-element image.
Two costs: the ``∈``/``∌`` reading is set membership, so the repeats teach wrong
notation; and ~150 of the sample's 274 tokens were repeated digits, inside a
hard 512-token ceiling that truncates from the RIGHT (i.e. eats the ``<|A|>``
block first).

All three ``_set`` copies now deduplicate. These tests fail if anyone reverts
that, or -- more likely -- routes a NEW multiset into a set-rendered line.
"""

from __future__ import annotations

import random
import re

import pytest

from olympiad_data.certification.oracles.abstract_algebra import _set as _set_oracle
from olympiad_data.generators.abstract_algebra.groups import _set as _set_groups
from olympiad_data.generators.abstract_algebra.rings import _set as _set_rings
from olympiad_data.generators.registry import GeneratorRegistry
import olympiad_data.generators  # noqa: F401  (populate the registry)

_COPIES = (("groups", _set_groups), ("rings", _set_rings), ("oracle", _set_oracle))

_BRACE = re.compile(r"\{([^{}]*)\}")


def _top_level_split(body: str) -> list[str]:
    """Split on commas OUTSIDE any (...)/[...] group.

    A naive ``body.split(",")`` shreds ``{(0,1,2),(1,0,2)}`` (38.15 renders
    permutations with ``_perm``) into ``(0``/``1``/``2)``/... and reports a
    bogus duplicate. The set holds two distinct permutations.
    """
    parts: list[str] = []
    depth = 0
    current = ""
    for ch in body:
        if ch in "([":
            depth += 1
        elif ch in ")]":
            depth -= 1
        if ch == "," and depth == 0:
            parts.append(current)
            current = ""
        else:
            current += ch
    parts.append(current)
    return [p.strip() for p in parts]


def _stage_generators() -> list[tuple[str, object]]:
    found = []
    for name in sorted(GeneratorRegistry._generators):
        gen = GeneratorRegistry.get(name)
        stage = getattr(gen, "stage", None)
        if isinstance(stage, str) and stage.split(".")[0] in ("38", "39", "40"):
            found.append((stage, gen))
    return found


def test_top_level_split_keeps_permutations_intact():
    """The detector's own parser -- if this breaks, the sweep below goes blind."""
    assert _top_level_split("(0,1,2),(1,0,2)") == ["(0,1,2)", "(1,0,2)"]
    assert _top_level_split("0,7,14") == ["0", "7", "14"]


@pytest.mark.parametrize("label,fn", _COPIES)
def test_set_renders_a_set_not_a_multiset(label, fn):
    assert fn([1, 1, 2, 3, 4]) == "{1,2,3,4}"
    assert fn((7 * j) % 49 for j in range(49)) == "{0,7,14,21,28,35,42}"
    assert fn([]) == "{}"


def test_the_three_copies_stay_byte_identical():
    """``oracles.abstract_algebra._set`` is a DELIBERATE independent recompute of
    the generators' answer strings -- the duplication is load-bearing for
    certification and must not be merged away. It must still agree byte-for-byte,
    or a certified answer and its generator disagree on rendering."""
    cases = [
        [1, 1, 2, 3, 4],
        [],
        [5],
        [(3 * j) % 15 for j in range(15)],
        sorted({x for x in range(12) if x % 3 == 0}),
        [9, 8, 7],
    ]
    for case in cases:
        rendered = {label: fn(list(case)) for label, fn in _COPIES}
        assert len(set(rendered.values())) == 1, f"copies diverged on {case}: {rendered}"


def test_no_stage_38_39_40_trace_line_prints_a_repeated_set_element():
    """The real gate: a new multiset routed into any set-rendered line fails here.

    Sweeps every emitted trace line of every 38/39/40 generator, not just the
    three lines known to have been broken -- a detector that only checks the
    lines we already suspected is how the 27.x verdict-leak fix shipped
    incomplete.
    """
    offenders: list[tuple[str, str]] = []
    for stage, gen in _stage_generators():
        rng = random.Random(99)
        for _ in range(120):
            for step in gen.generate(_rng=rng).steps:
                line = str(step.content)
                for body in _BRACE.findall(line):
                    if not body.strip():
                        continue
                    elements = _top_level_split(body)
                    if len(elements) != len(set(elements)):
                        offenders.append((stage, line))
    assert not offenders, (
        f"{len(offenders)} trace line(s) render a multiset with set braces; "
        f"first: {offenders[0]}"
    )


def test_field_refutation_image_line_is_the_true_image():
    """39.6 / 40.11 specifically: the printed image must equal the distinct image
    of j ↦ k·j mod n, and must not contain 1 (that absence IS the proof)."""
    checked = 0
    for registry_name in ("abstract_ring_39_6", "abstract_algebra_assembly_40_11"):
        gen = GeneratorRegistry.get(registry_name)
        rng = random.Random(4242)
        for _ in range(300):
            problem = gen.generate(_rng=rng)
            for step in problem.steps:
                line = str(step.content)
                match = re.search(r"(\d+)·j mod (\d+)∈\{([^}]*)\} ∌1", line)
                if not match:
                    continue
                k, n = int(match.group(1)), int(match.group(2))
                printed = [int(v) for v in match.group(3).split(",")]
                expected = sorted({(k * j) % n for j in range(n)})
                assert printed == expected, f"{registry_name}: {printed} != {expected}"
                assert 1 not in printed, f"{registry_name}: 1 in image, refutation is false"
                checked += 1
    assert checked > 0, "image line never matched -- the format moved, gate went blind"
