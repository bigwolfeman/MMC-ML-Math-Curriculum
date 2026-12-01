"""Bands 59-62 must GENERATE, not replay a fixed pool (D-12).

`scripts/audit_canned_instances.py` counts DISTINCT instances across seeds,
keyed on the `surface` field of `cert_payload` -- the tuple of raw givens the
builder drew, which is also what `verified_goal` interpolates into the visible
question. On 2026-08-01 it ranked 23 of the 44 generators in bands 59-62 as
saturated fixed pools, including three of the ten thinnest in the corpus:

    61.1 / 61.7   5 instances   (n in [2,6], derangements)
    62.3          5             (A=(0,0), B=(3k,4k) for k in [1,5])
    61.5          6             (n in [1,6], Catalan)
    61.3          7
    61.2.3        9
    62.2.1       15             (m1=5, m2=3 FIXED: one congruence system)
    59.2.3       20
    61.2.2       25   ... through 62.2.3 at 144

A five-instance stage is memorised in one pass no matter how hard its question
is spun, and these bands spin hard -- which is exactly why the detector missed
them until it stopped keying on `question_template`.

**Three of these stages cannot be widened, and that is asserted here too.**
61.1/61.7 (derangements), 61.5 (Catalan) and 62.7 (Catalan -> mod -> square)
are bounded by the 512-token ceiling rather than by their draw ranges; see
`BOUNDED_POOLS`. Pinning their exact size is the honest alternative to padding
them with instances that would lose their answer block to right-side
truncation.

Mutation-verified: `test_the_floor_catches_the_pre_repair_draw_ranges` replays
the pre-repair draws through the same measurement and asserts every one of
them fails. A floor nobody has seen fail is not evidence of anything.
"""
from __future__ import annotations

import base64
import collections
import json
import random

import pytest

import olympiad_data.generators  # noqa: F401  registers every generator
from olympiad_data.generators import verified_goal
from olympiad_data.generators.registry import GeneratorRegistry

# Matches `scripts/audit_canned_instances.py`'s small checkpoint, so a number
# measured here is directly comparable to one the audit prints.
DRAWS = 400

# `SyntheticMathDataset` truncates from the RIGHT at 512 tokens and the answer
# block is last, so a widened instance that renders longer takes the answer
# with it. Widening is exactly the edit that can do this.
CEILING = 512

# stage -> minimum distinct `surface` values required across DRAWS seeded draws.
# The comment is the pre-repair pool followed by the count measured after the
# 2026-08-01 widening; the floor is ~2/3 of the measured value, so a narrowed
# draw range fails here while coupon-collector noise does not. These are floors
# on a MEASUREMENT, not targets: widening a range should raise the measurement
# and leave this table alone.
MIN_DISTINCT_SURFACES: dict[str, int] = {
    "59.1": 260,    # 144 -> 400   m drawn with its SIGN, a and b to 40
    "59.2": 220,    # 28 -> 339    x in [1,40], gap in [0,40]
    "59.2.1": 220,  # 28 -> 339
    "59.2.3": 230,  # 20 -> 354
    "59.5": 260,    # 96 -> 397    x, y, k all widened
    "59.6": 220,    # 28 -> 339
    "61.2": 230,    # 33 -> 353    the whole feasible (V,k) triangle to V=60
    "61.2.1": 230,  # 33 -> 353
    "61.2.2": 250,  # 25 -> 381
    "61.2.3": 215,  # 9 -> 327     v in [2,999]
    "61.3": 190,    # 7 -> 292     n in [3,600]
    "61.4": 260,    # 106 -> 394   |G| drawn AND printed, per-element counts
    "61.6": 190,    # 40 -> 285    n in [2,12], m in [2, min(C_n,500)]
    "62.1": 230,    # 30 -> 353
    "62.2": 260,    # 60 -> 397    coprime modulus pairs + drawn target
    "62.2.1": 215,  # 15 -> 328
    "62.2.3": 230,  # 144 -> 350   residue drawn (>=2), `a` reconstructed
    "62.2.4": 260,  # 240 -> 394   (never flagged; pinned so it stays wide)
    "62.3": 260,    # 5 -> 395     every primitive triple, scale, sign, origin
    "62.4": 190,    # 40 -> 285
}

# The stages the 512-token ceiling caps. Each maps to the EXACT size of its
# admissible instance set, with the measured worst-case token count.
#
#   61.1 / 61.7  D_n renders all n+1 inclusion-exclusion terms (~45 tokens per
#                additional n): n=8 costs 509 tokens and n=9 costs 565. The
#                instance space is therefore n in [2,8], seven problems, and
#                widening it needs a recurrence-based renderer in
#                `verified_goal_leaf_steps_comb.py` plus a matching `_rg_*`
#                recompute -- not a wider draw range.
#   61.5         C_n is cheap in tokens (n=39 is 317) but the renderer ASSERTS
#                \binom{2n}{n} rather than deriving it, so a large n buys
#                instances by widening a magic jump. Capped at 18, where the
#                answer is still 9 digits.
#   62.7         Three leaves plus an 18-line assembly certificate cost ~480
#                tokens before any instance digit is printed. The admissible
#                set is every (n,m) whose rendered values total <= 15 digits:
#                97 pairs, worst 508 tokens. 16 digits would give 128 pairs at
#                511 tokens, one token of headroom.
#
# These three are EXPECTED to stay flagged by the canned-instance audit. That
# is the ceiling's verdict on a three-leaf assembly, not a missing repair.
BOUNDED_POOLS: dict[str, int] = {"61.1": 7, "61.7": 7, "61.5": 18, "62.7": 97}

ALL_STAGES = sorted(MIN_DISTINCT_SURFACES) + sorted(BOUNDED_POOLS)


def _surface(problem) -> str:
    payload = getattr(problem, "cert_payload", None)
    assert isinstance(payload, str) and payload.startswith("b64:"), (
        f"{problem.stage} has no b64 cert_payload; the instance cannot be identified"
    )
    data = json.loads(base64.urlsafe_b64decode(payload[4:]).decode("utf-8"))
    surface = data.get("surface")
    assert isinstance(surface, str) and surface, f"{problem.stage} payload has no surface"
    return surface


def _draw(stage: str, draws: int = DRAWS):
    names = GeneratorRegistry.for_stage(stage, instantiate=False)
    assert names, f"{stage} has no registered generator"
    generator = GeneratorRegistry.get(names[0])
    # NEVER pass `problem_type`: it routes some generators to frozen smoke-test
    # instances, and in this file it would select an edge-case lane the
    # training path never reaches (`curriculum/sampler.py:347` and
    # `datasets/shard_manager.py:952`/`1079` call `generate(difficulty=...)`).
    return [generator.generate(_rng=random.Random(seed)) for seed in range(draws)]


def _distinct_surfaces(problems) -> int:
    return len({_surface(problem) for problem in problems})


@pytest.mark.parametrize("stage", sorted(MIN_DISTINCT_SURFACES))
def test_stage_instance_space_is_not_a_fixed_pool(stage):
    measured = _distinct_surfaces(_draw(stage))
    floor = MIN_DISTINCT_SURFACES[stage]
    assert measured >= floor, (
        f"{stage} produced only {measured} distinct instances across {DRAWS} "
        f"seeds, below the {floor} floor. A saturated pool is memorised in one "
        f"pass regardless of how hard the question is spun -- widen the draw "
        f"range in verified_goal.py rather than lowering this number. "
        f"Cross-check with: scripts/audit_canned_instances.py --bands 59 62"
    )


@pytest.mark.parametrize("stage", sorted(BOUNDED_POOLS))
def test_the_token_bounded_stages_still_span_their_whole_admissible_set(stage):
    """These four cannot be widened, so they must at least be FULLY drawn.

    The failure this catches is narrowing, which is invisible in an audit that
    already expects the stage to be flagged: dropping 61.1 back to n in [2,6]
    would leave it flagged either way, and nothing else would notice.
    """
    bound = BOUNDED_POOLS[stage]
    measured = _distinct_surfaces(_draw(stage))
    # 62.7 draws uniformly from 97 pairs, so 400 draws leave a couple unseen
    # (coupon collector: E[seen] = 97*(1-e^(-400/97)) = 95).
    assert 0.95 * bound <= measured <= bound, (
        f"{stage} drew {measured} distinct instances; its admissible set is "
        f"{bound}. Below that is a narrowed range (the pool is small BECAUSE "
        f"of the 512-token ceiling, so shrinking it costs signal for nothing); "
        f"above it means the range grew and the token measurement in this "
        f"file's docstring has to be redone before the change is safe."
    )


def test_the_62_7_admissible_grid_is_the_measured_one():
    """The grid is derived, so assert the derivation, not just its size.

    `_MIXED_TRIPLE_DIGIT_BUDGET` is the only knob between this stage and a
    truncated answer block; raising it is a one-character edit whose cost is
    invisible without a tokenizer.
    """
    grid = verified_goal._MIXED_TRIPLE_GRID
    assert len(grid) == BOUNDED_POOLS["62.7"]
    assert verified_goal._MIXED_TRIPLE_DIGIT_BUDGET == 15, (
        "raising the digit budget to 16 measured 511 tokens against the 512 "
        "ceiling; re-measure exhaustively before changing it"
    )
    for n, m in grid:
        assert 2 <= m <= verified_goal._g_catalan(n), (
            f"({n},{m}): a modulus above C_n makes the second leaf a no-op and "
            f"the answer a constant for that n"
        )
        assert verified_goal._mixed_triple_digits(n, m) <= 15


def _trace_body(problem) -> tuple[str, ...]:
    """The rendered derivation: everything between `route:` and the first `prove_leaf:`."""
    contents = [step.content for step in problem.steps]
    start = next(i for i, c in enumerate(contents) if c.startswith("route:")) + 1
    end = next(i for i, c in enumerate(contents) if c.startswith("prove_leaf:"))
    return tuple(contents[start:end])


@pytest.mark.parametrize("stage", ALL_STAGES)
def test_every_instance_renders_a_derivation(stage):
    """No widened draw may reach the answer without shown work.

    Widening a range is the classic way to walk an op into a corner its
    renderer does not handle: the renderer returns `()`, the certificate
    scaffold still renders, and the stage silently becomes a magic jump from
    `given:` to `answer:` while certifying perfectly -- the exact defect that
    made 246 stages unlearnable-and-certified in this band's history.
    """
    for problem in _draw(stage):
        assert _trace_body(problem), (
            f"{stage} rendered no derivation lines for surface {_surface(problem)!r}; "
            f"the answer {problem.answer!r} is a magic jump from the given data"
        )


@pytest.mark.parametrize("stage", ALL_STAGES)
def test_the_question_determines_the_trace_shape(stage):
    """Same instance => same trace, token for token (the pretraining contract).

    At each position there is exactly one correct next token, so an instance
    admitting two derivations is an unlearnable target no matter how correct
    both are. Widening a draw range is precisely the edit that can introduce a
    branch the surface does not disclose -- 62.3 now picks a triple, a scale,
    a leg order and two signs, and every one of those has to show up in the
    printed points.
    """
    by_surface: dict[str, set[tuple[str, ...]]] = collections.defaultdict(set)
    for problem in _draw(stage):
        by_surface[_surface(problem)].add(_trace_body(problem))
    ambiguous = {s: bodies for s, bodies in by_surface.items() if len(bodies) > 1}
    assert not ambiguous, (
        f"{stage}: {len(ambiguous)} instance(s) produced more than one trace. "
        f"First: {next(iter(ambiguous.items()))}"
    )


@pytest.mark.parametrize("stage", ALL_STAGES)
def test_the_same_instance_always_gets_the_same_answer(stage):
    """The answer must be a function of the surface.

    The surface is what the question states, so an instance with two answers is
    a stage whose target is not determined by its input -- the answer-collision
    defect, reachable here by widening a parameter that the surface does not
    print.
    """
    by_surface: dict[str, set[str]] = collections.defaultdict(set)
    for problem in _draw(stage):
        by_surface[_surface(problem)].add(str(problem.answer))
    collisions = {s: a for s, a in by_surface.items() if len(a) > 1}
    assert not collisions, f"{stage}: {collisions}"


@pytest.mark.parametrize("stage", ALL_STAGES)
def test_the_answer_distribution_did_not_collapse(stage):
    """A wider instance space that answers one thing taught nothing.

    The modal share is capped well below the 50% the answer-distribution audit
    treats as guessable; the tightest stage here measures 23%.
    """
    answers = collections.Counter(str(problem.answer) for problem in _draw(stage))
    modal = answers.most_common(1)[0][1] / sum(answers.values())
    assert len(answers) > 1, f"{stage} has a single answer across {DRAWS} draws"
    assert modal <= 0.35, (
        f"{stage}'s most common answer covers {modal:.1%} of {DRAWS} draws; a "
        f"widened instance space that funnels back onto one answer is "
        f"guessable without the derivation"
    )


# ---------------------------------------------------------------------------
# Mutation verification: the pre-repair draw ranges, replayed.
# ---------------------------------------------------------------------------
#
# Reconstructed from the code these stages ran before 2026-08-01 (they are not
# read back out of git: the tree carries unrelated uncommitted work). Only the
# SURFACE is replayed, because the surface is the whole of what the floor above
# measures.


def _pre_59_2(rng: random.Random) -> str:
    x = max(1, rng.choice((2, 3, 5, 7)))
    return f"x={x}, y={x + rng.randint(0, 6)}"


def _pre_61_1(rng: random.Random) -> str:
    return f"n={rng.randint(2, 6)}"


def _pre_61_2_2(rng: random.Random) -> str:
    return f"left={rng.randint(2, 6)}, right={rng.randint(2, 6)}"


def _pre_62_1(rng: random.Random) -> str:
    k = rng.randint(2, 6)
    return f"{k}x={k * rng.randint(1, 6)}"


def _pre_62_2(rng: random.Random) -> str:
    r1, m1 = rng.randint(0, 4), rng.choice([5, 7])
    r2, m2 = rng.randint(0, 2), rng.choice([3, 4])
    return f"x≡{r1 % m1} (mod {m1}), x≡{r2 % m2} (mod {m2}), target mod 4"


def _pre_62_3(rng: random.Random) -> str:
    k = rng.randint(1, 5)
    return f"A=(0,0), B=({3 * k},{4 * k})"


def _pre_62_7(rng: random.Random) -> str:
    return f"c=C_{rng.randint(3, 7)}, modulus {rng.randint(4, 9)}"


PRE_REPAIR = {
    "59.2": (_pre_59_2, 28),
    "61.1": (_pre_61_1, 5),
    "61.2.2": (_pre_61_2_2, 25),
    "62.1": (_pre_62_1, 30),
    "62.2": (_pre_62_2, 60),
    "62.3": (_pre_62_3, 5),
    "62.7": (_pre_62_7, 30),
}


@pytest.mark.parametrize("stage", sorted(PRE_REPAIR))
def test_the_floor_catches_the_pre_repair_draw_ranges(stage):
    """Every gate in this file has to be shown failing on the old behaviour."""
    build, expected_pool = PRE_REPAIR[stage]
    surfaces = {build(random.Random(seed)) for seed in range(DRAWS)}
    assert len(surfaces) == expected_pool, (
        f"the {stage} pre-repair shim drew {len(surfaces)} instances, not the "
        f"{expected_pool} the audit measured; the shim no longer replays the "
        f"defect and proves nothing"
    )
    bound = MIN_DISTINCT_SURFACES.get(stage) or BOUNDED_POOLS[stage]
    if stage in BOUNDED_POOLS:
        # The bounded stages are asserted with a window, not a floor: the old
        # range fails it from below.
        assert len(surfaces) < 0.95 * bound
    else:
        assert len(surfaces) < bound


@pytest.mark.parametrize("stage", sorted(PRE_REPAIR))
def test_the_repaired_stage_beats_its_own_pre_repair_pool(stage):
    build, _ = PRE_REPAIR[stage]
    before = len({build(random.Random(seed)) for seed in range(DRAWS)})
    after = _distinct_surfaces(_draw(stage))
    assert after > before, f"{stage}: {before} -> {after} is not a widening"


# ---------------------------------------------------------------------------
# Token ceiling. Widening instances is the operation that breaks it.
# ---------------------------------------------------------------------------


@pytest.fixture(scope="module")
def measure():
    """Tokenize through the same spin+format path training uses."""
    transformers = pytest.importorskip("transformers")
    from olympiad_data.core.formatter import ProblemFormatter
    from olympiad_data.core.tokenizer import create_special_tokens_dict
    from olympiad_data.language import PHRASE_BANKS
    from olympiad_data.language.spinner import WordSpinner

    try:
        tokenizer = transformers.AutoTokenizer.from_pretrained("bigcode/starcoder2-15b")
    except Exception as exc:  # no cached tokenizer on this machine
        pytest.skip(f"StarCoder2 tokenizer unavailable: {exc}")
    tokenizer.add_special_tokens(create_special_tokens_dict())
    formatter = ProblemFormatter()
    spinner = WordSpinner(PHRASE_BANKS, seed=0)

    def _worst(stage: str) -> int:
        worst = 0
        for problem in _draw(stage):
            text = formatter.format(spinner.spin_problem(problem)).text
            # +1 for the EOS SyntheticMathDataset appends before truncating.
            worst = max(
                worst, len(tokenizer(text, add_special_tokens=False)["input_ids"]) + 1
            )
        return worst

    return _worst


@pytest.mark.parametrize("stage", ALL_STAGES)
def test_a_widened_instance_still_fits_under_the_ceiling(stage, measure):
    worst = measure(stage)
    assert worst <= CEILING, (
        f"{stage} now renders {worst} tokens worst-of-{DRAWS}, over the "
        f"{CEILING} ceiling. Truncation is right-side, so this stage trains a "
        f"scratchpad with a cut-off answer. Shrink the INSTANCE range that was "
        f"widened -- never a derivation line."
    )
