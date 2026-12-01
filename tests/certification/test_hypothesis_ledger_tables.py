"""84.2's theorem bank is spread across three tables that must agree.

Adding a ledger row means touching all of:

* ``generators.verified_goal_breadth_c4._LEDGERS`` / ``_LEDGER_EVIDENCE``
  -- the instance space and the evidence each hypothesis binds to;
* ``generators.verified_goal_steps_c4._HYPOTHESIS`` / ``_EVIDENCE`` /
  ``_CONCLUSION`` -- how the derivation renders;
* ``certification.oracles._answer_bind_c81_84._LEDGER_NAMES`` -- how the
  independent verifier recovers the theorem name from the hypothesis set.

They are deliberately NOT one shared object: the oracle re-derives the answer
so that a builder mistake fails certification instead of being agreed with. The
cost of that independence is that they can drift, and every way they drift is
silent:

* a hypothesis missing from ``_HYPOTHESIS`` is SKIPPED by the renderer
  (``continue``), so the trace certifies a set it never showed -- one line
  short, with no error anywhere;
* a set missing from ``_CONCLUSION`` degrades the gate to ``⋀ᵢHᵢ=1``, which
  states no theorem, so the stage teaches bookkeeping instead of mathematics;
* an evidence string missing from ``_EVIDENCE`` renders ``⊤``;
* a set missing from ``_LEDGER_NAMES`` makes the oracle ``_Skip`` -- the answer
  stops being independently checked and certification still passes.

None of those raise. This file is what turns them into failures.
"""
from __future__ import annotations

import random

import pytest

import olympiad_data.generators  # noqa: F401  registers every generator
from olympiad_data.certification.oracles._answer_bind_c81_84 import _LEDGER_NAMES
from olympiad_data.generators.registry import GeneratorRegistry
from olympiad_data.generators.verified_goal_breadth_c4 import (
    _LEDGER_EVIDENCE,
    _LEDGERS,
)
from olympiad_data.generators.verified_goal_steps_c4 import (
    _CONCLUSION,
    _EVIDENCE,
    _HYPOTHESIS,
)

LEDGERS = sorted(_LEDGERS)


@pytest.mark.parametrize("name", LEDGERS)
def test_the_oracle_recovers_the_theorem_name_from_its_hypothesis_set(name):
    """`_LEDGER_NAMES` is keyed by the ORDERED tuple, so reordering breaks it."""
    preconditions = _LEDGERS[name]
    assert _LEDGER_NAMES.get(preconditions) == name, (
        f"the oracle does not recognise {name}'s hypothesis tuple "
        f"{preconditions}. `_b_84_2` raises `_Skip` on an unknown key, which "
        f"means the answer silently stops being independently verified while "
        f"certification still reports PASS."
    )


@pytest.mark.parametrize("name", LEDGERS)
def test_every_hypothesis_renders_and_every_evidence_string_resolves(name):
    for precondition in _LEDGERS[name]:
        assert precondition in _HYPOTHESIS, (
            f"{name}'s hypothesis {precondition!r} has no symbol; "
            f"`_hypothesis_ledger_bind` SKIPS unmapped preconditions, so the "
            f"trace would be one line short of the set it certifies"
        )
        assert precondition in _LEDGER_EVIDENCE, (
            f"{name}'s hypothesis {precondition!r} has no evidence string, so "
            f"the builder cannot ever bind it and the ledger can only be blocked"
        )
        assert _LEDGER_EVIDENCE[precondition] in _EVIDENCE, (
            f"{name}'s evidence for {precondition!r} "
            f"({_LEDGER_EVIDENCE[precondition]!r}) is not in `_EVIDENCE`, so it "
            f"renders as the placeholder ⊤"
        )


@pytest.mark.parametrize("name", LEDGERS)
def test_every_ledger_states_a_theorem_rather_than_a_tautology(name):
    assert frozenset(_LEDGERS[name]) in _CONCLUSION, (
        f"{name} has no entry in `_CONCLUSION`, so its gate degrades to "
        f"`⋀ᵢHᵢ=1` -- a line that says the hypotheses are all bound and names "
        f"no consequence. The stage would teach set bookkeeping, not the theorem."
    )


def test_no_two_ledgers_share_a_hypothesis_set():
    """The set is the key in two of the three tables, so it must identify one row."""
    seen: dict[frozenset, str] = {}
    for name, preconditions in _LEDGERS.items():
        key = frozenset(preconditions)
        assert key not in seen, (
            f"{name} and {seen[key]} have the same hypothesis set {sorted(key)}. "
            f"`_CONCLUSION` and `_LEDGER_NAMES` are keyed by it, so one of them "
            f"would render the other's conclusion and certify against the "
            f"other's answer."
        )
        seen[key] = name
        assert len(set(preconditions)) == len(preconditions), (
            f"{name} repeats a hypothesis: {preconditions}"
        )


def test_the_rendered_trace_shows_every_hypothesis_and_names_the_conclusion():
    """The live end-to-end claim: shape and content, on every ledger.

    Drawn rather than constructed, so it exercises the builder's own instance
    draw. Asserts one wit/gap line per hypothesis (the count is what a silent
    `continue` in the renderer breaks) and that the gate carries the theorem's
    conclusion rather than the `⋀ᵢHᵢ` fallback.
    """
    generator = GeneratorRegistry.get("verified_goal_84_2")
    unseen = dict(_LEDGERS)
    seen_verdicts: set[str] = set()
    for seed in range(4000):
        if not unseen and len(seen_verdicts) == 2 * len(_LEDGERS):
            break
        problem = generator.generate(_rng=random.Random(seed), difficulty=1.0)
        name = problem.answer.rsplit("_", 1)[0]
        preconditions = _LEDGERS[name]
        seen_verdicts.add(problem.answer)
        unseen.pop(name, None)

        ledger = [
            step.content for step in problem.steps
            if step.content.startswith(("wit: H", "gap: H"))
        ]
        assert len(ledger) == len(preconditions), (
            f"{name} rendered {len(ledger)} hypothesis lines for "
            f"{len(preconditions)} hypotheses: {ledger}"
        )
        for index, precondition in enumerate(preconditions, start=1):
            assert _HYPOTHESIS[precondition] in ledger[index - 1], (
                f"{name} hypothesis {index} ({precondition}) is not on its "
                f"line: {ledger[index - 1]!r}"
            )
        assert "⊤" not in " ".join(ledger), (
            f"{name} rendered an unresolved evidence placeholder: {ledger}"
        )

        gate = [s.content for s in problem.steps if s.content.startswith("gate:")]
        assert len(gate) == 1, gate
        conclusion = _CONCLUSION[frozenset(preconditions)]
        assert gate[0].endswith(conclusion), (
            f"{name} gate does not name its conclusion: {gate[0]!r}"
        )
        blocked = problem.answer.endswith("_blocked")
        assert gate[0].startswith("gate: ⊬" if blocked else "gate: ⊢"), (
            f"{name} turnstile disagrees with the answer {problem.answer!r}: "
            f"{gate[0]!r}"
        )
        assert blocked == any(line.startswith("gap:") for line in ledger), (
            f"{name}: the verdict and the presence of a gap line disagree"
        )

    assert not unseen, f"never drew a sample for {sorted(unseen)}"
    assert len(seen_verdicts) == 2 * len(_LEDGERS), (
        f"only {len(seen_verdicts)} of {2 * len(_LEDGERS)} verdicts are "
        f"reachable: missing "
        f"{sorted({f'{n}_{v}' for n in _LEDGERS for v in ('applies', 'blocked')} - seen_verdicts)}"
    )


def test_the_instance_space_is_the_full_subset_lattice():
    """Every hypothesis subset must be reachable, not just the drop-one ones.

    D-12: the stage used to draw `all bound, or exactly one dropped`, a
    10-instance space. The lattice is what takes it to 44, and nothing else in
    the builder would notice if a future edit narrowed it back.
    """
    generator = GeneratorRegistry.get("verified_goal_84_2")
    expected = sum(2 ** len(pre) for pre in _LEDGERS.values())
    surfaces = set()
    for seed in range(8000):
        problem = generator.generate(_rng=random.Random(seed), difficulty=1.0)
        given = [s.content for s in problem.steps if s.content.startswith("given:")]
        surfaces.add(given[0].removeprefix("given: "))  # the whole surface; no family tag since 2026-09-04
    assert len(surfaces) == expected, (
        f"{len(surfaces)} distinct ledger instances reachable, expected "
        f"{expected} (one per hypothesis subset per theorem)"
    )
