"""The answer readers outside the trainer, in both record formats.

``ir/views.py``, ``ir/eval_ladder.py``, ``growth/math_eval.py``, the RL
parsers, ``SyntheticMathDataset`` and the ID-based ``TokenWeighter`` read the
think_boxed record (``core/record_format.py``) when given a bound format, and
read the tag record exactly as before when not. The tag golden digests were
captured from the HEAD 58a0a0d modules (``_reader_golden.py``); the
think_boxed tests assert the grammar and the answer span, and every one reads
the answer through the shared ``\\boxed{}`` scanner.
"""
from __future__ import annotations

import functools

import pytest
import torch

import _reader_golden as G
import _record_format_fixtures as fx
from olympiad_data.core.formatter import ProblemFormatter
from olympiad_data.core.record_format import MODE_THINK_BOXED, RecordFormatConfig, last_boxed_content

THINK = RecordFormatConfig(mode=MODE_THINK_BOXED)
EOS = "<|endoftext|>"
FMT = THINK.bind(EOS)

# HEAD 58a0a0d, captured by running _reader_golden on `git show HEAD:<module>`.
GOLDEN_VIEWS = "0a0a57e10fc630ce44fa6830fdb57f3ff6a51a0a9b31fbb53b06c3c46d65d73a"
GOLDEN_LADDER = "4093e776052b29473c6e09f232892eb69b22ed9e3640e511cba7593fe0e141a7"
GOLDEN_MATH_EVAL = "13775e4602077b27e7db2587e039d77504e3a3ec61893d66d9f29a640bccd7e8"
GOLDEN_SYNTHETIC = ("eee53d08f1dfe7b9921b63230af820f145ce7794f76458eede2b405106b8a3c4", 515)
GOLDEN_TOKEN_WEIGHTER = "d51f93343313334396274c5b79ff8e428f80fc86b3ce536f28b88c9900fe4243"


@functools.lru_cache(maxsize=None)
def _tag_tokenizer():
    from olympiad_data.vocab import build_augmented_tokenizer

    return build_augmented_tokenizer(tokenizer_name=fx.SMOLLM2, local_files_only=True)[0]


@functools.lru_cache(maxsize=None)
def _think_tokenizer():
    from olympiad_data.vocab import build_augmented_tokenizer

    return build_augmented_tokenizer(tokenizer_name=fx.SMOLLM2, record_format=THINK, local_files_only=True)[0]


# ---------------------------------------------------------------------------
# Tag mode: byte-identical to HEAD
# ---------------------------------------------------------------------------


def test_tag_mode_views_are_byte_identical_to_head():
    from olympiad_data.ir import views

    assert G.views_digest(views) == GOLDEN_VIEWS


def test_tag_mode_ladder_is_byte_identical_to_head():
    from olympiad_data.ir import eval_ladder, views

    assert G.ladder_digest(eval_ladder, views) == GOLDEN_LADDER


def test_tag_mode_math_eval_is_byte_identical_to_head():
    from growth import math_eval

    assert G.math_eval_digest(math_eval) == GOLDEN_MATH_EVAL


def test_tag_mode_synthetic_tokenization_is_byte_identical_to_head():
    from olympiad_data.datasets import synthetic
    from olympiad_data.datasets.tokenizer import MaskedTokenizer

    formatter = ProblemFormatter()
    formatted = []
    for problem in fx.corpus():
        try:
            formatted.append(formatter.format(problem))
        except ValueError:
            continue
    assert len(formatted) == GOLDEN_SYNTHETIC[1]
    tokenizer = MaskedTokenizer(_tag_tokenizer(), tier=10)
    assert G.synthetic_digest(synthetic, tokenizer, formatted) == GOLDEN_SYNTHETIC[0]


def test_tag_mode_token_weighter_is_byte_identical_to_head():
    from olympiad_data.training import token_weights

    assert G.token_weighter_digest(token_weights, _tag_tokenizer()) == GOLDEN_TOKEN_WEIGHTER


# ---------------------------------------------------------------------------
# ir/views.py
# ---------------------------------------------------------------------------


def test_think_views_are_dsl_records_with_the_answer_in_the_last_box():
    from olympiad_data.ir.render import render_trace
    from olympiad_data.ir.views import ViewKind, render_answer_only_views, render_views

    for surf in G.ir_surfaces(range(10)):
        docs = render_views(surf.record, alt_record=surf.alt, record_format=FMT)
        docs += render_answer_only_views(surf.record, alt_record=surf.alt, record_format=FMT)
        for doc in docs:
            assert "<|S|>" not in doc.text and "<|A|>" not in doc.text
            assert doc.text.endswith(f"\\boxed{{{doc.answer}}}{EOS}")
            assert last_boxed_content(doc.text) == surf.record.answer
            assert doc.text.count("<think>") == 1 and doc.text.count("</think>") == 1
        natural = docs[0]
        assert natural.view is ViewKind.NATURAL
        assert natural.text == FMT.render_dsl(surf.record.natural_question,
                                              render_trace(surf.record).splitlines(), surf.record.answer).text
        direct = [d for d in docs if d.view is ViewKind.DIRECT][0]
        assert direct.text == f"{surf.record.natural_question}\n<think>\n</think>\n\\boxed{{{surf.record.answer}}}{EOS}"


# ---------------------------------------------------------------------------
# ir/eval_ladder.py
# ---------------------------------------------------------------------------


def test_think_ladder_prompts_and_scores_through_the_box():
    from olympiad_data.ir import eval_ladder
    from olympiad_data.ir.views import ViewKind, render_view

    items, texts = [], []
    for surf in G.ir_surfaces(range(6)):
        for lane in eval_ladder.LADDER_LANES:
            item = eval_ladder.build_ladder_item(surf.record, lane, seen_dag=False, record_format=FMT)
            kind = ViewKind.FORMAL if lane == "formal_program" else ViewKind.NATURAL
            gold = render_view(surf.record, kind, record_format=FMT).text
            assert item.prompt.endswith("\n") and "<|" not in item.prompt
            assert item.prompt == FMT.dsl_prompt(item.prompt.split("\n<think>\n", 1)[0],
                                                 item.known_trace_prefix.splitlines())
            assert gold.startswith(item.prompt)
            items += [item, item]
            texts += [gold[len(item.prompt):], "garbage line\n</think>\n\\boxed{-1}" + EOS]
    metrics, rows = eval_ladder.score_ladder_outputs(items, texts, record_format=FMT)
    for gold_row, bad_row in zip(rows[::2], rows[1::2]):
        assert gold_row["answer_correct"] and gold_row["extracted"] == gold_row["gold"]
        assert bad_row["extracted"] == "-1" and not bad_row["answer_correct"]
        if gold_row["lane"] != "formal_program":
            assert gold_row["trace_parseable"] and gold_row["dag_match"], gold_row["parse_error"]
    assert metrics["natural_question"]["all"]["answer_em"] == 0.5


# ---------------------------------------------------------------------------
# growth/math_eval.py
# ---------------------------------------------------------------------------


def _think_ids(question="Evaluate $\\frac{3}{4} + \\frac{1}{8}$.", steps=("x", "y"), answer="\\frac{7}{8}"):
    text = FMT.render_dsl(question, list(steps), answer).text
    return _think_tokenizer()(text, add_special_tokens=False)["input_ids"], text


def test_math_eval_places_the_boxed_answer_by_offsets():
    from growth import math_eval

    tok = _think_tokenizer()
    ids, text = _think_ids()
    mask = math_eval.boxed_answer_mask(tok, ids, FMT)
    covered = tok.decode([i for i, m in zip(ids, mask.tolist()) if m])
    assert "\\frac{7}{8}" in covered and len(covered) <= len("{\\frac{7}{8}}")
    boundary = math_eval.boxed_prompt_boundary(mask)
    assert not mask[:boundary].any() and mask[boundary]
    assert tok.decode(ids[:boundary]).endswith("\\boxed")
    assert math_eval.resolve_scratch_id(tok, FMT) == tok.convert_tokens_to_ids("<think>") == 49152
    assert math_eval.scratch_boundary(ids, 49152) == ids.index(49152) + 1


def test_math_eval_teacher_forced_metrics_read_the_answer_mask():
    from growth import math_eval

    tok = _think_tokenizer()
    ids, _ = _think_ids()
    mask = math_eval.boxed_answer_mask(tok, ids, FMT)
    batch = torch.tensor([ids])
    logits = torch.zeros(1, len(ids), len(tok))
    for t in range(len(ids) - 1):
        logits[0, t, ids[t + 1]] = 20.0
    good = math_eval.teacher_forced_metrics(logits, batch, None, None, answer_mask=mask.unsqueeze(0))
    assert good["answer_top1_acc"] == 1.0 and good["answer_tokens"] == int(mask.sum())
    assert good["docs_with_answer"] == 1
    logits[0, :, :] = 0.0
    logits[0, :, 3] = 20.0
    bad = math_eval.teacher_forced_metrics(logits, batch, None, None, answer_mask=mask.unsqueeze(0))
    assert bad["answer_top1_acc"] == 0.0
    with pytest.raises(ValueError, match="answer_mask"):
        math_eval.teacher_forced_metrics(logits, batch, None, None)


def test_math_eval_gen_em_reads_the_last_box_without_a_raw_fallback():
    from growth import math_eval

    texts = ["<think>\na\n</think>\n\\boxed{\\frac{7}{8}}" + EOS, "\\boxed{1} \\boxed{2}", "<|A|>5<|/A|>", "5", ""]
    golds = ["\\frac{7}{8}", "2", "5", "5", ""]
    result = math_eval.score_gen_em(texts, golds, record_format=FMT)
    assert [row["correct"] for row in result["per_sample"]] == [True, True, False, False, False]
    assert result["answerable"] == 2 and result["num_correct"] == 2
    assert result["per_sample"][2]["pred"] is None


def test_math_eval_boxed_mask_refuses_a_record_without_a_box():
    from growth import math_eval

    tok = _think_tokenizer()
    ids = tok("no answer here" + EOS, add_special_tokens=False)["input_ids"]
    with pytest.raises(ValueError, match="no closed"):
        math_eval.boxed_answer_mask(tok, ids, FMT)


# ---------------------------------------------------------------------------
# RL parsers (reward route final_answer_exactness reads their answer)
# ---------------------------------------------------------------------------


def test_rl_record_parser_is_strict_and_reads_nested_braces():
    from olympiad_data.rl.rollout import default_parsers, record_answer_parser

    parse = record_answer_parser(THINK)
    ok = parse("<think>\n1+1\n</think>\n\\boxed{\\frac{1}{2}}", {"answer": "answer", "text": "completion_text"})
    assert ok.ok and ok.artifacts == {"answer": "\\frac{1}{2}"}
    for text in ("answer: 5", "5", "\\boxed{}", "\\boxed{7"):
        failed = parse(text, {"answer": "answer"})
        assert not failed.ok and failed.error == "no_answer"
    fbox = default_parsers(RecordFormatConfig(mode=MODE_THINK_BOXED, answer_wrapper="\\fbox{}"))["record_answer_v1"]
    assert fbox("\\boxed{1} \\fbox{2}", {"answer": "answer"}).artifacts == {"answer": "2"}
    assert default_parsers()["record_answer_v1"]("\\boxed{3}", {"answer": "answer"}).artifacts == {"answer": "3"}


@pytest.mark.parametrize(
    "text,expected",
    [
        ("\\boxed{\\frac{1}{2}}", "\\frac{1}{2}"),
        ("\\boxed{1} then \\boxed{\\frac{7}{8}}", "\\frac{7}{8}"),
        ("\\boxed{\\sqrt{2}+1}", "\\sqrt{2}+1"),
        ("\\boxed {5}", "5"),
    ],
)
def test_rl_prose_parser_reads_the_last_balanced_box(text, expected):
    from olympiad_data.rl.rollout import math_answer_parser

    parsed = math_answer_parser(text, {"answer": "answer"})
    assert parsed.ok and parsed.artifacts["answer"] == expected


def test_rl_run_config_carries_the_record_format():
    from olympiad_data.rl.run_config import RLRunConfig

    base = {"schema_version": 1, "name": "x", "selection": "sel", "counts": {"sample": 1, "eval": 1},
            "output_root": "out"}
    assert RLRunConfig.from_dict(base).record_format is None
    config = RLRunConfig.from_dict({**base, "record_format": {"mode": "think_boxed", "answer_wrapper": "\\fbox{}"}})
    assert config.record_format == RecordFormatConfig(mode="think_boxed", answer_wrapper="\\fbox{}")
    with pytest.raises(ValueError, match="unknown key"):
        RLRunConfig.from_dict({**base, "record_format": {"mode": "think_boxed", "wrapper": "x"}})


# ---------------------------------------------------------------------------
# SyntheticMathDataset and the ID-based TokenWeighter
# ---------------------------------------------------------------------------


def test_synthetic_dataset_tokenizes_think_records_like_the_shards():
    from types import SimpleNamespace

    from olympiad_data.datasets.shard_manager import ShardManager
    from olympiad_data.datasets.synthetic import SyntheticMathDataset
    from olympiad_data.datasets.tokenizer import MaskedTokenizer

    tokenizer = MaskedTokenizer(_think_tokenizer(), tier=10, olympiad_vocabulary=False)
    formatter = ProblemFormatter(format_mode=MODE_THINK_BOXED, record_format=FMT)
    dataset = SyntheticMathDataset(tokenizer=tokenizer, curriculum_mixer=None, word_spinner=None,
                                   formatter=formatter, max_seq_len=512)
    shard_self = SimpleNamespace(tokenizer=tokenizer, eos_token_id=tokenizer.eos_token_id)
    checked = 0
    for problem in fx.corpus()[:120]:
        try:
            formatted = formatter.format(problem)
        except ValueError:
            continue
        ours = dataset._tokenize(formatted)
        theirs = ShardManager._tokenize(shard_self, formatted)
        for key in ("input_ids", "labels", "attention_mask", "answer_mask"):
            assert torch.equal(ours[key], theirs[key]), key
        answer = tokenizer.decode(ours["input_ids"][ours["answer_mask"]].tolist())
        assert formatted.text[formatted.answer_start_idx:formatted.answer_end_idx] in answer
        checked += 1
    assert checked > 50


def test_token_weighter_reads_the_record_tokens_in_think_mode():
    from olympiad_data.training.token_weights import TokenWeighter

    tok = _think_tokenizer()
    weighter = TokenWeighter(tok, record_format=FMT)
    assert weighter.token_categories["structure"] == {49152, 49153, 49154, 49155}
    assert weighter.token_categories["step_markers"] == set()
    ids = torch.tensor([49152, 49153, 49154, 49155, 0])
    assert torch.equal(weighter.get_weights_for_ids(ids), torch.tensor([0.3, 0.3, 0.3, 0.3, 3.0]))
    with pytest.raises(ValueError, match="not one id"):
        TokenWeighter(_tag_tokenizer(), record_format=FMT)
