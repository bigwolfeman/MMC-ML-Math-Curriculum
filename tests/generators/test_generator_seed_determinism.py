"""A seeded draw must replay. `generate(_rng=Random(k))` has to mean something.

Every sampling path in this repo -- the shard manager, every audit harness in
`scripts/`, every measurement in `tests/generators/` -- draws with
`generator.generate(_rng=random.Random(seed))` and treats the result as a
reproducible sample. For a large family of generators that was simply false:
`_rng` was swallowed into `**kwargs` and never read, and the operands came from
the process-wide `random` module. Same seed, different problem, every run.

That is worse than an inconvenience, because it is **invisible**. Nothing
errors. A stage audit reports a defect rate; re-running it to confirm the fix
draws a different sample and reports a different rate, and there is no way to
tell a real repair from a resample. Every "measured N/M draws" figure taken
over one of these generators was unrepeatable, and the shard seed recorded in a
training run did not identify the data the run actually saw.

Two distinct failure modes are gated here, and only the first is obvious:

1. **`_rng` accepted and ignored** -- draws come from the global module.
2. **`_rng` honoured in `generate()` and then abandoned** -- the operands are
   drawn in a helper that reaches for `random.*` itself, so a per-method rebind
   at the top of `generate()` fixes nothing. This was the harder half: the
   whole point of the second sweep was that a helper is out of reach of the
   caller's stream unless the stream is threaded into it by hand.

There is a third form worth naming because it defeats `random.seed()` too:

    rng = random.Random()          # <- fresh, OS-seeded, shadows the caller's

`symbol_spin.spin_symbol` does exactly this when passed no rng, so **any bare
`spin_times()` / `spin_cdot()` call is unseedable** -- not merely global-seeded,
but unreachable by `random.seed()` at all. A trace that spins its own operator
glyphs that way is nondeterministic in the corpus even when the arithmetic is
pinned. `variable_evaluation` below is exactly that case.

## What the test does

For every registered generator except the stage -2 quarantine, draw twice with
the *same* `_rng` seed while **perturbing the global RNG in between**. A
generator that reads only its own stream is unaffected by the perturbation; one
that reaches past it is not. Any difference in the question, the answer, or a
single trace line fails.

## Two-way ledger

`KNOWN_NON_REPRODUCIBLE` is a record of remaining debt, not a suppression list.
The test fails when a generator *not* on it is non-reproducible, and equally
when a listed one starts passing. A known-defect list that silently absorbs a
fix is how debt becomes permanent.
"""
from __future__ import annotations

import random

import pytest

import olympiad_data.generators  # noqa: F401  registers every generator
from olympiad_data.generators.registry import GeneratorRegistry

# Seeds are fixed so a failure is reproducible, but detection itself is
# probabilistic for offenders whose non-determinism is confined to one lane:
# `variable_evaluation` only spins its unseeded glyph in the quadratic lane, so
# a single seed exposes it ~43% of the time. SEEDS is the broad sweep; a
# generator already on the ledger that survives it gets LEDGER_SEEDS before we
# will believe it was repaired, which puts the false "it's fixed now" rate
# around 1e-12 rather than 1 in 5.
SEEDS = tuple(range(12))
LEDGER_SEEDS = tuple(range(60))

# Frozen 2026-08-01, measured over 1,210 generators. This list should only
# ever SHRINK.
KNOWN_NON_REPRODUCIBLE = frozenset({
    # algebra/polynomials.py, algebra/quadratic.py -- helpers draw from the
    # global module; owned by a concurrent repair.
    "polynomial_expansion",
    "polynomial_factoring",
    "quadratic_equation",
    "quadratic_formula",
    # `variable_evaluation` WAS here and is now FIXED (2026-08-01), which is the
    # ledger working as designed -- this test failed on the entry rather than
    # letting the repair pass unnoticed. It called `spin_cdot()` with no rng in
    # `generate_reasoning`, so `spin_symbol` built a fresh OS-seeded
    # `random.Random()`: the arithmetic was pinned but the TRACE flipped between
    # U+00B7 and '*' across runs of the same seed. That is a non-unique target at
    # that token position -- the one thing the pretraining contract forbids
    # outright -- and it was unreachable by `random.seed()`, so no amount of
    # seeding a harness would have exposed it. The glyph is now drawn once from
    # the seeded rng in `_generate_quadratic_single` / `_generate_linear_two_var`
    # and carried in `problem_data`. Verified: 0/400 draws differ under a
    # perturbed global RNG, and seed 7 yields 1 distinct trace body over 300
    # redraws.
    #
    # The general defect survives it: `spin_symbol(type, rng=None)` still
    # OS-seeds, and there are ~22 bare call sites left across 8 files. Those are
    # a separate open item -- this ledger only covers generators whose OUTPUT
    # currently varies.
})


def _fingerprint(problem) -> tuple:
    """Everything a training sample is built from: question, answer, trace."""
    return (
        problem.question_template,
        problem.answer,
        tuple(step.content for step in problem.steps),
    )


def _quarantined_names() -> frozenset[str]:
    """Generators parked on the negative stage sentinel; never trained."""
    names: set[str] = set()
    for stage, registered in GeneratorRegistry._by_stage.items():
        if isinstance(stage, int) and stage < 0:
            names.update([registered] if isinstance(registered, str) else registered)
    return frozenset(names)


def _replays(generator, seeds) -> bool:
    """True if the same `_rng` seed replays across a global-RNG perturbation."""
    for seed in seeds:
        random.seed(11111)
        first = generator.generate(difficulty=1.0, _rng=random.Random(seed))
        # Move the global stream somewhere unrelated. A generator drawing only
        # from `_rng` cannot notice; one reaching past it produces a different
        # problem here.
        random.seed(99999)
        for _ in range(5):
            random.random()
        second = generator.generate(difficulty=1.0, _rng=random.Random(seed))
        if _fingerprint(first) != _fingerprint(second):
            return False
    return True


def _sweep() -> tuple[set[str], set[str], list[tuple[str, str]], list[str]]:
    """Returns (non_reproducible, rejects_rng, undrawable, needs_corpus)."""
    live = sorted(set(GeneratorRegistry._generators) - _quarantined_names())
    non_reproducible: set[str] = set()
    rejects_rng: set[str] = set()
    undrawable: list[tuple[str, str]] = []
    # The ReAct bridge generators read jsonl corpora that are materialised by
    # `scripts/materialize_react.py` and are not in the repo. A checkout that
    # has not run it cannot measure them -- that is an environment gap, not a
    # generator defect, so it is reported rather than failed.
    needs_corpus: list[str] = []

    for name in live:
        try:
            generator = GeneratorRegistry.get(name)
        except Exception as exc:  # noqa: BLE001
            undrawable.append((name, f"instantiate: {type(exc).__name__}: {exc}"))
            continue
        try:
            replays = _replays(generator, SEEDS)
        except TypeError as exc:
            if "_rng" in str(exc):
                rejects_rng.add(name)
            else:
                undrawable.append((name, f"TypeError: {exc}"))
            continue
        except FileNotFoundError:
            needs_corpus.append(name)
            continue
        except Exception as exc:  # noqa: BLE001
            undrawable.append((name, f"{type(exc).__name__}: {exc}"))
            continue
        if not replays:
            non_reproducible.add(name)
        elif name in KNOWN_NON_REPRODUCIBLE:
            # Escalate before crediting a repair -- see LEDGER_SEEDS.
            if not _replays(generator, LEDGER_SEEDS):
                non_reproducible.add(name)

    return non_reproducible, rejects_rng, undrawable, needs_corpus


@pytest.fixture(scope="module")
def swept():
    return _sweep()


def test_no_new_generator_ignores_its_seed(swept) -> None:
    non_reproducible, _, _, _ = swept
    regressed = sorted(non_reproducible - KNOWN_NON_REPRODUCIBLE)
    assert not regressed, (
        f"{len(regressed)} generator(s) produce a different problem from the "
        f"same `_rng` seed once the global RNG moves, so no seeded audit or "
        f"shard over them can be replayed: {regressed[:10]}\n"
        f"The cause is almost always a draw that reaches past the caller's "
        f"stream: `random.randint(...)` in a helper, or `rng = random.Random()` "
        f"shadowing the argument, or a bare `spin_times()` (which builds its "
        f"own OS-seeded Random and is not even fixable with `random.seed`). "
        f"Thread the caller's rng in; do NOT add the name to "
        f"KNOWN_NON_REPRODUCIBLE to get green."
    )


def test_the_ledger_shrinks_and_never_grows(swept) -> None:
    non_reproducible, _, _, _ = swept
    repaired = sorted(KNOWN_NON_REPRODUCIBLE - non_reproducible)
    assert not repaired, (
        f"{len(repaired)} generator(s) in KNOWN_NON_REPRODUCIBLE now replay "
        f"their seed. Remove them from the list: {repaired}"
    )


def test_every_generator_accepts_an_rng(swept) -> None:
    _, rejects_rng, _, _ = swept
    assert not rejects_rng, (
        f"{sorted(rejects_rng)} raise TypeError on `_rng`. Every seeded harness "
        f"in this repo passes it, and a generator that rejects it is not merely "
        f"unseeded -- it is skipped entirely and silently by anything that "
        f"catches TypeError (see `tests/generators/test_max_digits_is_honoured.py`)."
    )


def test_every_generator_can_actually_draw(swept) -> None:
    """Not a determinism failure -- but an unmeasurable generator hollows out
    the sweep above, so it must not pass unnoticed."""
    _, _, undrawable, _ = swept
    assert not undrawable, (
        f"{len(undrawable)} generator(s) raised while drawing at difficulty "
        f"1.0, so their seed determinism is UNMEASURED: {undrawable[:10]}"
    )


def test_report_generators_whose_corpus_is_not_materialised(swept) -> None:
    """Named, not failed: these need `scripts/materialize_react.py`.

    They ARE unmeasured, which is why this reports by name instead of passing
    quietly -- but a checkout that has not fetched GSM8K/QASC/StrategyQA is a
    normal state of this repo, not a defect in the generator.
    """
    _, _, _, needs_corpus = swept
    if needs_corpus:
        pytest.skip(
            f"seed determinism UNMEASURED for {len(needs_corpus)} generator(s) "
            f"whose source corpus is not on disk: {sorted(needs_corpus)}. "
            f"Run scripts/materialize_react.py to include them."
        )


def test_the_sweep_still_covers_the_curriculum(swept) -> None:
    """Tripwire: the ledger means nothing if the sweep stops reaching generators."""
    covered = len(set(GeneratorRegistry._generators) - _quarantined_names())
    assert covered > 1_100, (
        f"the sweep only reached {covered} generators; the frozen ledger was "
        f"built against 1,210 and is no longer describing the same registry"
    )
