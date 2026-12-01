"""Band 85 gates: the typed-IR bridge is the only band with questions we did
not write, so the usual generator assumptions have to be re-checked rather than
inherited.

Every threshold here is MEASURED, not chosen: the comments record the observed
value and the assertion sits a deliberate margin away, so a real regression
trips it and normal sampling noise does not.
"""

from __future__ import annotations

import collections
import json
import random
import re
from pathlib import Path

import pytest

import mmc.generators  # noqa: F401  registers every generator
from mmc.generators.ir_bridge import (
    IR_POOL_SOURCES,
    depth_bucket,
    load_ir_pool,
)
from mmc.generators.registry import GeneratorRegistry

CEILING = 512
ROOT = Path(__file__).resolve().parents[2]

LANES = {
    "85.1": "ir_bridge_gsm8k_85_1",
    "85.2": "ir_bridge_gsm8k_85_2",
    "85.3": "ir_bridge_gsm8k_85_3",
    "85.4": "ir_bridge_gsm8k_85_4",
    "85.5": "ir_bridge_gsm8k_85_5",
}

# Exact min/max over the WHOLE normalized pool (not a sample), 2026-08-10. The
# pool is a fixed file set and normalization is deterministic, so any change here
# means the pool, the normalizer, or the renderer moved.
LINE_BOUNDS = {
    "85.1": (6, 10),
    "85.2": (8, 13),
    "85.3": (10, 17),
    "85.4": (12, 30),
    "85.5": (2, 13),
}

# No model wrote a trace line anywhere in this band. Base records lift GSM8K's
# own <<expr=result>> annotations and counterfactuals perturb them; the teacher
# model only ever rewrote QUESTIONS, and only rewrites that preserve the source's
# exact number multiset are admitted.


@pytest.fixture(scope="module")
def pool():
    return load_ir_pool()


def _draw(name: str, count: int):
    generator = GeneratorRegistry.get(name)
    return [
        generator.generate(_rng=random.Random(seed), difficulty=1.0)
        for seed in range(count)
    ]


def test_every_lane_is_registered():
    for stage, name in LANES.items():
        assert GeneratorRegistry.for_stage(stage, instantiate=False) == [name], (
            f"stage {stage} does not resolve to {name}; band 85 is unreachable "
            "from the curriculum"
        )


def test_pool_is_the_three_v3_sources(pool):
    """`compiler_augmented` and `paraphrase_pairs` are unions of the parts.

    Loading either would double-count every base record, which would quietly
    reweight the band toward the originals. The teacher paraphrases ARE included
    again since the D-21 rebuild put a fidelity gate on them (2026-08-11);
    before it, 38.9% carried the model's scaffold in the question and 33.1% no
    longer stated the numbers their own IR uses. Both now measure 0.00%.
    """

    assert len(IR_POOL_SOURCES) == 3
    assert all("_v3" in source for source in IR_POOL_SOURCES), (
        "band 85 must read the v3 rebuild; v2 base records are 21.0% defective"
    )
    assert not any("compiler_augmented" in s for s in IR_POOL_SOURCES)
    assert not any("paraphrase_pairs" in s for s in IR_POOL_SOURCES)
    # 3,512 base + 20,449 counterfactuals + 2,562 gated paraphrases = 26,523,
    # minus 1,346 that still trip the residual derivation check and 15 whose
    # normalized natural view exceeds the 512-token ceiling.
    assert sum(len(records) for records in pool.values()) == 25_162


@pytest.mark.parametrize("stage", sorted(LANES))
def test_the_trace_contains_no_english(stage):
    """`generators/CLAUDE.md`: "Scratchpads must contain only mathematical
    notation. No English words, abbreviations, or natural language of any kind."

    Records lifted from GSM8K name facts after a nearby noun -- 2,530 distinct
    English words over 9,613 facts before `ir/normalize.py` existed, including
    `from` (56x) and `with` (21x). Each is a language token the model must
    predict inside the trace for zero mathematical information.
    """

    identifier = re.compile(r"\b[a-z][a-z0-9_]*\b")
    offenders = []
    for problem in _draw(LANES[stage], 400):
        for step in problem.steps:
            head, _, body = step.content.partition(":")
            for token in identifier.findall(body if _ else step.content):
                # Canonical symbols only: a..z, a1.., and relation targets r0..
                if re.fullmatch(r"[a-z]\d*|r\d+", token):
                    continue
                offenders.append((step.content, token))
    assert not offenders, (
        f"{stage}: English survived into the trace: {offenders[:5]}"
    )


@pytest.mark.parametrize("stage", sorted(LANES))
def test_compute_lines_do_one_operation(stage):
    """No magic jumps: "Every step must show exactly one transformation."

    15.0% of compute lines did more than one before normalization. The residual
    is the deliberate exception -- splitting `45 ÷ 55 × 440 = 360` produces the
    non-terminating `9/11`, which the renderer must re-expand as division, so
    the split would ADD a line and still leave a two-operator one. Those stay
    inline; the ceiling below is set above the measured 2.7% residual.
    """

    operators = re.compile(r"[+−×÷]")
    multi = total = 0
    for problem in _draw(LANES[stage], 400):
        for step in problem.steps:
            if step.content.startswith(("given:", "derive:", "goal:", "answer:")):
                continue
            total += 1
            if len(operators.findall(step.content.split("=")[0])) > 1:
                multi += 1
    assert total, f"{stage}: no compute lines found; the probe is broken"
    assert multi / total < 0.06, (
        f"{stage}: {multi}/{total} = {multi / total:.1%} of compute lines do "
        "more than one operation"
    )


def test_depth_buckets_partition_the_pool(pool):
    for name, records in pool.items():
        assert records, f"depth lane {name} is empty"
        for record in records:
            assert depth_bucket(len(record.relations)) == name


def test_no_record_loses_its_answer_block_to_truncation():
    """The 512 ceiling, which right-side truncation makes an answer-loss bug.

    `load_ir_pool` already drops records over the ceiling (7 of them, all in
    the deepest lane after normalization split their chains). This test is the
    independent check that the filter actually ran, measured on the real
    training path rather than on the filter's own arithmetic.
    """

    transformers = pytest.importorskip("transformers")
    from mmc.core.tokenizer import create_special_tokens_dict

    tokenizer = transformers.AutoTokenizer.from_pretrained("bigcode/starcoder2-15b")
    tokenizer.add_special_tokens(create_special_tokens_dict())

    from mmc.core.formatter import ProblemFormatter
    from mmc.language.banks import PHRASE_BANKS
    from mmc.language.spinner import WordSpinner

    # The real training path: spin, then format. Same as
    # `scripts/audit_token_budget.py`, so the two cannot disagree.
    formatter = ProblemFormatter()
    spinner = WordSpinner(PHRASE_BANKS)
    worst = {}
    for stage, name in LANES.items():
        texts = [
            formatter.format(spinner.spin_problem(problem)).text
            for problem in _draw(name, 300)
        ]
        encoded = tokenizer(texts, add_special_tokens=False)["input_ids"]
        worst[stage] = max(len(ids) + 1 for ids in encoded)  # +1 for the EOS
    over = {stage: n for stage, n in worst.items() if n > CEILING}
    assert not over, (
        f"band 85 traces exceed the {CEILING}-token ceiling: {over}. Truncation "
        "is right-side, so these samples ship without their answer block. Drop "
        "the offending records from the pool -- unlike a synthetic stage there "
        "is no instance to shrink."
    )


@pytest.mark.parametrize("stage", sorted(LANES))
def test_line_counts_match_the_declared_substage_bounds(stage):
    """`curriculum/stages.py` declares min_steps/max_steps per substage."""

    from mmc.curriculum.stages import SUBSTAGE_CONFIGS

    low, high = LINE_BOUNDS[stage]
    config = SUBSTAGE_CONFIGS[stage]
    assert (config.min_steps, config.max_steps) == (low, high), (
        "declared step bounds drifted from the measured ones"
    )
    counts = [len(problem.steps) for problem in _draw(LANES[stage], 400)]
    assert low <= min(counts) and max(counts) <= high, (
        f"{stage} produced {min(counts)}-{max(counts)} lines, declared {low}-{high}"
    )


@pytest.mark.parametrize("stage", sorted(LANES))
def test_one_question_yields_exactly_one_trace(stage):
    """The pretraining contract's hard requirement: trace SHAPE must be a
    function of the question. Two traces for one question is a non-unique
    target at every differing position, which is unlearnable regardless of
    whether both traces are correct.

    Measured 0 conflicts in 1500 draws per lane. Repeat questions DO occur --
    the pool is sampled with replacement -- so this checks that repeats agree,
    which is the property that matters.
    """

    seen: dict[str, tuple[str, ...]] = {}
    conflicts = []
    for problem in _draw(LANES[stage], 1200):
        body = tuple(step.content for step in problem.steps)
        previous = seen.setdefault(problem.question_template, body)
        if previous != body:
            conflicts.append(problem.question_template[:80])
    assert not conflicts, (
        f"{stage}: {len(conflicts)} questions produced two different traces: "
        f"{conflicts[:3]}"
    )


@pytest.mark.parametrize("stage", sorted(LANES))
def test_answers_are_not_guessable(stage):
    """Measured modal share 1.3-2.1% and 638-738 distinct answers per 1500
    draws. The audit's guessability flag is modal >= 50%; 10% is a generous
    ceiling that still catches a pool collapsing onto a few values.
    """

    answers = collections.Counter(
        str(problem.answer) for problem in _draw(LANES[stage], 1000)
    )
    modal = max(answers.values()) / sum(answers.values())
    assert len(answers) >= 300, f"{stage}: only {len(answers)} distinct answers"
    assert modal < 0.10, f"{stage}: modal answer takes {modal:.1%} of draws"


def test_the_mis_parse_signature_is_actually_excluded():
    """`gsm8k_train_1830` is the worked example in `derivation_defect`: the
    converter never grounded "$3.00", emitted ``r2 := r1 × r1``, and the
    counterfactual pass then shipped 10.24 where the answer is 9.60. If this
    ever passes back into the pool, band 85 is teaching wrong arithmetic.
    """

    from mmc.ir.normalize import derivation_defect
    from mmc.ir.serialize import record_from_dict

    from mmc.core.local_data import require_local_file

    path = require_local_file(ROOT / "data/ir/gsm8k_v2/gsm8k_ir.train.jsonl", "build it with scripts/convert_gsm8k_to_ir.py")
    record = None
    with path.open() as handle:
        for line in handle:
            payload = json.loads(line)
            if payload["problem_id"] == "gsm8k_train_1830":
                record = record_from_dict(payload)
                break
    assert record is not None, "the worked example vanished from the base pool"
    assert derivation_defect(record) is not None

    drawn = {
        problem.question_template
        for name in LANES.values()
        for problem in _draw(name, 200)
    }
    assert not any("Chad is hosting a BBQ" in q for q in drawn)


def test_the_word_spinner_leaves_real_prose_alone():
    """These questions are final text, not templates.

    The training path spins every question (`datasets/synthetic.py`). Spinning
    is `{{SLOT}}`-only, so raw GSM8K prose passes through untouched -- but that
    is a property of the spinner, not a guarantee, and a spinner that ever
    learned to rewrite words would corrupt real prose silently.
    """

    from mmc.language.banks import PHRASE_BANKS
    from mmc.language.spinner import WordSpinner

    spinner = WordSpinner(PHRASE_BANKS)
    for stage, name in LANES.items():
        for problem in _draw(name, 60):
            assert spinner.spin(problem.question_template) == (
                problem.question_template
            ), f"{stage}: the spinner rewrote a real natural-language question"


def test_questions_carry_no_unresolved_slot_markers():
    for stage, name in LANES.items():
        for problem in _draw(name, 100):
            assert "{{" not in problem.question_template
            assert "}}" not in problem.question_template
            for step in problem.steps:
                assert "{{" not in step.content


def test_traces_end_on_the_answer_they_ship():
    for stage, name in LANES.items():
        generator = GeneratorRegistry.get(name)
        for problem in _draw(name, 200):
            assert generator.validate(problem)
            assert problem.steps[-1].content == f"answer: {problem.answer}"
