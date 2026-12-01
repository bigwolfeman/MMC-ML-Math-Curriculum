"""The think_boxed record format (core/record_format.py) for the SmolLM2 runs.

Golden bytes for both record kinds, the \\boxed{} span scan, the tokenizer
(exactly the configured tokens, single ids, base EOS), the answer-weight mask
from character offsets through shards, tool pools, collation, the weighter
and the grader, and the mean-row embedding resize.
"""
from __future__ import annotations

import functools
import json

import pytest
import torch

import _record_format_fixtures as fx
import _tool_variant_fixtures as tvfx
from olympiad_data.core.formatter import ProblemFormatter
from olympiad_data.core.record_format import (
    RecordFormatConfig,
    find_boxed_spans,
    last_response_span,
    last_boxed_content,
    record_token_manifest,
    token_answer_mask,
)
from olympiad_data.core.types import ReasoningStep, SpunProblem
from olympiad_data.datasets.batching import collate_records
from olympiad_data.datasets.shard_manager import ShardManager
from olympiad_data.datasets.tool_variants import ToolRecordPool
from olympiad_data.training.answer_weighter import AnswerTokenWeighter
from olympiad_data.training.grading import (
    compute_aime_accuracy,
    extract_answer_from_boxed,
    extract_boxed,
    normalize_answer,
)
from olympiad_data.training.teacher_forcing import align_causal_answer_mask, align_causal_labels

THINK = RecordFormatConfig(mode="think_boxed")
EOS = "<|endoftext|>"

# Digests of the think_boxed rendering of the fixture corpus (600 problems;
# the 85 with more than 40 steps hash their error), default and custom tokens.
GOLDEN_THINK_CORPUS = ("66ac96a8ebbccdf4255f94e828ba48bf4f2f15fc095458f9c1c3fc3b38aa9c37", 600)
GOLDEN_CUSTOM_CORPUS = ("126c4e6e80f5cb8ecf35aee69c77923d929f909d468e1bd24ca279599a8792bd", 600)

QUESTION = "Evaluate $\\frac{3}{4} + \\frac{1}{8}$."
STEPS = ("$\\frac{3}{4} = \\frac{6}{8}$", "$\\frac{6}{8} + \\frac{1}{8} = \\frac{7}{8}$")
ANSWER = "\\frac{7}{8}"
GOLDEN_DSL = (
    "Evaluate $\\frac{3}{4} + \\frac{1}{8}$.\n"
    "<think>\n"
    "$\\frac{3}{4} = \\frac{6}{8}$\n"
    "$\\frac{6}{8} + \\frac{1}{8} = \\frac{7}{8}$\n"
    "</think>\n"
    "\\boxed{\\frac{7}{8}}<|endoftext|>"
)
# Spec 03 §3.1: the response is the program's stdout (1476), not the DSL answer (1,476).
GOLDEN_PYTHON = (
    "Calculate $18 × 82$?\n"
    "<tool_call>\n"
    "<function=python>\n"
    "<parameter=code>\n"
    "print(18 * 82)\n"
    "</parameter>\n"
    "</function>\n"
    "</tool_call>\n"
    "<tool_response>\n"
    "1476\n"
    "</tool_response><|endoftext|>"
)


def _spun(question: str, steps, answer: str) -> SpunProblem:
    return SpunProblem(
        question=question,
        steps=tuple(ReasoningStep(content=s) for s in steps),
        answer=answer,
        original=fx._problem(question, answer),
    )


@functools.lru_cache(maxsize=None)
def _think(config: RecordFormatConfig = THINK):
    from olympiad_data.vocab import build_augmented_tokenizer

    return build_augmented_tokenizer(tokenizer_name=fx.SMOLLM2, record_format=config, local_files_only=True)


def _row(stage: str, lane_seed: int = 0) -> dict:
    return tvfx.real_rows(stage)[lane_seed]


# ---------------------------------------------------------------------------
# Golden bytes
# ---------------------------------------------------------------------------


def test_dsl_record_golden_bytes_and_indices():
    formatter = ProblemFormatter(format_mode="think_boxed", record_format=THINK.bind(EOS))
    f = formatter.format(_spun(QUESTION, STEPS, ANSWER))
    assert f.text == GOLDEN_DSL
    assert f.input_end_idx == len(QUESTION)
    assert f.text[f.scratch_start_idx:].startswith("<think>\n")
    assert f.answer_text == ANSWER == f.text[f.answer_start_idx:f.answer_end_idx]
    assert formatter.parse_formatted_text(f.text) == {"question": QUESTION, "steps": list(STEPS), "answer": ANSWER}


def test_dsl_record_has_no_step_numbering_and_strips_a_prewrapped_answer():
    formatter = ProblemFormatter(format_mode="think_boxed", record_format=THINK.bind(EOS))
    f = formatter.format(_spun("Q?", ["a", "b"] * 7, "\\boxed{42}"))
    assert f.text == "Q?\n<think>\n" + "a\nb\n" * 7 + "</think>\n\\boxed{42}<|endoftext|>"
    for problem in fx.corpus():
        if len(problem.steps) <= 40:
            text = formatter.format(problem).text
            assert "<|" + "0|>" not in text and "<|S|>" not in text and "<|A|>" not in text


def test_think_corpus_golden_digest_default_and_custom_tokens():
    default = ProblemFormatter(format_mode="think_boxed", record_format=THINK.bind(EOS))
    assert fx.format_digest(default, fx.corpus()) == GOLDEN_THINK_CORPUS
    custom = RecordFormatConfig(
        mode="think_boxed", tool_open="<tool>", tool_close="</tool>",
        think_open="<reason>", think_close="</reason>", answer_wrapper="\\fbox{}",
    ).bind("</s>")
    formatter = ProblemFormatter(format_mode="think_boxed", record_format=custom)
    assert fx.format_digest(formatter, fx.corpus()) == GOLDEN_CUSTOM_CORPUS
    text = formatter.format(_spun("Q?", ["x=1"], "1")).text
    assert text == "Q?\n<reason>\nx=1\n</reason>\n\\fbox{1}</s>"
    tool = custom.render_tool("Q?", "python", "print(1)", "1").text
    assert tool == (
        "Q?\n<tool>\n<function=python>\n<parameter=code>\nprint(1)\n</parameter>\n</function>\n</tool>\n"
        "<tool_response>\n1\n</tool_response></s>"
    )


def test_tool_record_golden_bytes_python_and_a_lean_record_needs_spans():
    fmt = THINK.bind(EOS)
    row = _row("2.3")
    record = fmt.render_tool(row["question"], row["tool"], row["body"], row["response"])
    assert record.text == GOLDEN_PYTHON
    assert record.answer == row["response"] == "1476"
    assert record.text[record.label_start:].startswith("<tool_call>\n<function=python>\n")
    lean = _row("16.9")
    with pytest.raises(ValueError, match="needs its answer_spans"):
        fmt.render_tool(lean["question"], lean["tool"], lean["body"], "")


# ---------------------------------------------------------------------------
# \boxed{} span scan
# ---------------------------------------------------------------------------


@pytest.mark.parametrize(
    "text, content",
    [
        ("x \\boxed{85}", "85"),
        ("\\boxed{\\frac{1}{2}}", "\\frac{1}{2}"),
        ("\\boxed{{1, 2, 3}}", "{1, 2, 3}"),
        ("\\boxed{\\{1, 2\\}}", "\\{1, 2\\}"),
        ("\\boxed{a\\}b}", "a\\}b"),
        ("\\boxed{1} then \\boxed{2}", "2"),
        ("\\boxed{f(\\boxed{3})}", "f(\\boxed{3})"),
        ("\\boxed{x_{i}^{2}} tail", "x_{i}^{2}"),
        ("\\boxed{}", ""),
    ],
)
def test_last_boxed_content_counts_nested_and_escaped_braces(text, content):
    assert last_boxed_content(text) == content
    assert extract_answer_from_boxed(text) == content
    assert extract_boxed(text) == content


@pytest.mark.parametrize("text", ["no box", "\\boxed{12", "\\boxed{{1, 2}", "\\boxed{1} \\boxed{2"])
def test_unclosed_or_absent_box_has_no_answer(text):
    expected = "1" if text.startswith("\\boxed{1} ") else None
    assert last_boxed_content(text) == expected


def test_spans_are_character_offsets():
    text = "q\n\\boxed{\\frac{1}{2}}<|endoftext|>"
    assert find_boxed_spans(text) == [(9, 20)]
    assert text[9:20] == "\\frac{1}{2}"


def test_render_refuses_unbalanced_answers_and_reserved_tokens():
    fmt = THINK.bind(EOS)
    for bad in ("{1, 2", "1}{2", "a}"):
        with pytest.raises(ValueError, match="unbalanced"):
            fmt.render_dsl("Q?", ["x"], bad)
        # a tool response is a print, not a LaTeX group: braces need no balance
        assert fmt.render_tool("Q?", "python", "print(1)", bad).answer == bad
    with pytest.raises(ValueError, match="reserved"):
        fmt.render_dsl("Q <think>?", ["x"], "1")
    with pytest.raises(ValueError, match="reserved"):
        fmt.render_dsl("Q?", ["x </think>"], "1")
    with pytest.raises(ValueError, match="reserved"):
        fmt.render_tool("Q?", "python", "print('<|endoftext|>')", "1")
    with pytest.raises(ValueError, match="reserved"):
        fmt.render_tool("Q?", "python", "print(1)", "</tool_call>")
    with pytest.raises(ValueError, match="unknown tool"):
        fmt.render_tool("Q?", "bash", "echo 1", "1")


def test_a_response_with_braces_reads_back_exactly():
    fmt = THINK.bind(EOS)
    for response in ("{1, 2, 3}", "\\{0\\}", "(\\frac{1}{2}, {3})", "{}", "{1, 2"):
        record = fmt.render_tool("Q?", "python", "print(1)", response)
        assert record.answer == response == fmt.extract_response(record.text)
        assert fmt.extract_answer(record.text) is None  # no \\boxed{} in a tool record


@pytest.mark.parametrize(
    "block, message",
    [
        ({"mode": "think"}, "mode"),
        ({"mode": "think_boxed", "answer_wrapper": "[]"}, "answer_wrapper"),
        ({"mode": "think_boxed", "tool_open": "<think>"}, "distinct"),
        ({"mode": "think_boxed", "think_open": "<th ink>"}, "whitespace"),
        ({"mode": "think_boxed", "extra": 1}, "unknown key"),
    ],
)
def test_config_block_rejects_bad_values(block, message):
    with pytest.raises(ValueError, match=message):
        RecordFormatConfig.from_mapping(block)


def test_formatter_mode_needs_its_format():
    with pytest.raises(ValueError):
        ProblemFormatter(format_mode="think_boxed")
    with pytest.raises(ValueError):
        ProblemFormatter(record_format=THINK.bind(EOS))
    assert RecordFormatConfig.from_mapping(None).mode == "tags"


# ---------------------------------------------------------------------------
# Tokenizer
# ---------------------------------------------------------------------------


def test_tokenizer_gains_exactly_the_configured_tokens():
    tokenizer, formatter = _think()
    assert len(tokenizer) == 49152 + 4
    assert formatter.get_special_tokens_list() == ["<think>", "</think>", "<tool_call>", "</tool_call>"]
    for expected_id, token in enumerate(formatter.get_special_tokens_list(), start=49152):
        assert tokenizer.convert_tokens_to_ids(token) == expected_id
        assert tokenizer.encode(token, add_special_tokens=False) == [expected_id]
    vocab = tokenizer.get_vocab()
    for absent in ("<|S|>", "<|/S|>", "<|A|>", "<|/A|>", "<|0|>", "<|pad|>", "<|eos|>", "<|mask|>", "<|tool|>"):
        assert absent not in vocab
    assert tokenizer.eos_token == EOS and tokenizer.eos_token_id == 0
    assert tokenizer.encode(EOS, add_special_tokens=False) == [0]
    assert formatter.record_format.eos_token == tokenizer.eos_token
    assert tokenizer.pad_token_id == tokenizer.eos_token_id


def test_custom_tool_token_is_added_instead_of_tool_call():
    config = RecordFormatConfig(mode="think_boxed", tool_open="<tool>", tool_close="</tool>")
    tokenizer, _ = _think(config)
    assert tokenizer.encode("<tool>", add_special_tokens=False) == [49154]
    assert tokenizer.encode("</tool>", add_special_tokens=False) == [49155]
    assert "<tool_call>" not in tokenizer.get_vocab()
    assert len(tokenizer.encode("<tool_call>", add_special_tokens=False)) > 1


def test_manifest_records_tokens_ids_eos_and_new_row_init():
    tokenizer, formatter = _think()
    manifest = record_token_manifest(tokenizer, formatter.record_format)
    assert [(t["role"], t["token"], t["id"], t["new_row"]) for t in manifest["tokens"]] == [
        ("think_open", "<think>", 49152, True),
        ("think_close", "</think>", 49153, True),
        ("tool_open", "<tool_call>", 49154, True),
        ("tool_close", "</tool_call>", 49155, True),
    ]
    assert manifest["eos"] == {"token": EOS, "id": 0, "source": "base tokenizer eos_token"}
    assert (manifest["base_vocab_size"], manifest["vocab_size"]) == (49152, 49156)
    assert manifest["new_row_init"]["ids"] == [49152, 49153, 49154, 49155]
    assert manifest["new_row_init"]["method"] == "mean of the existing rows"
    assert manifest["record_format"]["answer_wrapper"] == "\\boxed{}"
    json.dumps(manifest)


def test_dsl_record_tokenizes_with_one_eos_at_the_end_and_labels_from_think():
    tokenizer, formatter = _think()
    f = formatter.format(_spun(QUESTION, STEPS, ANSWER))
    tokens = ShardManager._tokenize(fx.shard_self(tokenizer), f)
    ids = tokens["input_ids"].tolist()
    assert ids[-1] == 0 and ids.count(0) == 1
    assert ids.count(49152) == 1 and ids.count(49153) == 1
    labels = tokens["labels"].tolist()
    first = next(i for i, label in enumerate(labels) if label != -100)
    assert ids[first] == 49152
    assert tokenizer.decode(ids) == GOLDEN_DSL


# ---------------------------------------------------------------------------
# Answer-weight mask
# ---------------------------------------------------------------------------


def _expected_mask(tokenizer, text: str, span) -> list:
    offsets = tokenizer(text, return_offsets_mapping=True)["offset_mapping"]
    return [bool(e > s and s < span[1] and e > span[0]) for s, e in offsets]


@pytest.mark.parametrize("answer", ["85", "\\frac{7}{8}", "{1, 2, 3}", "−72", "min=−5,max=−1", "(1, 2)"])
def test_shard_answer_mask_is_exactly_the_tokens_of_the_boxed_span(answer):
    tokenizer, formatter = _think()
    f = formatter.format(_spun(QUESTION, STEPS, answer))
    me = fx.shard_self(tokenizer)
    for tokens in (ShardManager._tokenize(me, f), ShardManager._tokenize_batch(me, [f])[0]):
        mask = tokens["answer_mask"].tolist()
        assert mask == _expected_mask(tokenizer, f.text, (f.answer_start_idx, f.answer_end_idx))
        offsets = tokenizer(f.text, return_offsets_mapping=True)["offset_mapping"]
        inside = [o for o, m in zip(offsets, mask) if m]
        assert min(s for s, _ in inside) <= f.answer_start_idx and max(e for _, e in inside) >= f.answer_end_idx
        # nothing outside \boxed{...}: at most the one brace a token shares with the content
        assert min(s for s, _ in inside) >= f.answer_start_idx - 1
        assert max(e for _, e in inside) <= f.answer_end_idx + 1
    if answer == "85":
        assert "".join(tokenizer.decode([i]) for i, m in zip(tokens["input_ids"].tolist(), mask) if m) == "85"


def test_token_answer_mask_edges():
    assert token_answer_mask([(0, 2), (2, 3), (3, 5), (5, 6), (0, 0)], (3, 5)) == [False, False, True, False, False]
    assert token_answer_mask([(0, 4), (4, 6)], (3, 5)) == [True, True]
    assert token_answer_mask([(0, 3), (5, 7)], (3, 5)) == [False, False]


def test_weighter_weights_exactly_the_shifted_answer_mask():
    tokenizer, formatter = _think()
    f = formatter.format(_spun(QUESTION, STEPS, ANSWER))
    tokens = ShardManager._tokenize(fx.shard_self(tokenizer), f)
    labels = align_causal_labels(tokens["labels"].unsqueeze(0))
    mask = align_causal_answer_mask(tokens["answer_mask"].unsqueeze(0))
    weighter = AnswerTokenWeighter(tokenizer, answer_weight=10.0, answer_span="offsets")
    weights = weighter.get_weights_for_batch(None, labels, answer_mask=mask)
    valid = labels != -100
    assert torch.equal(weights[mask & valid], torch.full_like(weights[mask & valid], 10.0))
    assert torch.equal(weights[~mask & valid], torch.ones_like(weights[~mask & valid]))
    assert torch.equal(weights[~valid], torch.zeros_like(weights[~valid]))
    assert int((mask & valid).sum()) == int(tokens["answer_mask"].sum())
    stats = weighter.get_answer_token_stats(labels, weights=weights, answer_mask=mask)
    assert stats["answer_tokens"] == int(tokens["answer_mask"].sum())
    with pytest.raises(ValueError, match="needs answer_mask"):
        weighter.get_weights_for_batch(None, labels)
    tags = AnswerTokenWeighter(tvfx.FakeTokenizer(), answer_weight=10.0)
    with pytest.raises(ValueError, match="answer_mask given"):
        tags.get_weights_for_batch(None, labels, answer_mask=mask)


def _think_pool(tmp_path, rows=None, **kwargs):
    """The real fixture pool's Python rows (its 16.9 Lean rows were admitted
    before Spec 03 R-1 and carry no response), in the record format."""
    tokenizer, formatter = _think()
    root = tvfx.write_pool(tmp_path / "pool", {"2.3": tvfx.real_rows("2.3") if rows is None else rows})
    return ToolRecordPool(root, tokenizer, eos_token_id=0, record_format=formatter.record_format, **kwargs), tokenizer, formatter


def test_tool_pool_renders_every_row_with_the_response_as_the_answer_span(tmp_path):
    pool, tokenizer, formatter = _think_pool(tmp_path)
    fmt = formatter.record_format
    count = 0
    for stage in pool.stages():
        for raw, row in zip(tvfx.real_rows(stage), pool.rows(stage)):
            text = fmt.render_tool(raw["question"], raw["tool"], raw["body"], raw["response"]).text
            ids = row.input_ids.tolist()
            assert tokenizer.decode(ids) == text
            assert ids[row.label_start] == 49154 and ids[-1] == 0
            span = last_response_span(text)
            assert row.answer_mask.tolist() == _expected_mask(tokenizer, text, span)
            assert text[span[0]:span[1]] == raw["response"]
            assert tokenizer.decode(row.input_ids[row.answer_mask].tolist()) == raw["response"]
            record = pool.make_record(row, stage=stage, category="current")
            assert torch.equal(record["answer_mask"], row.answer_mask)
            assert (record["labels"][: row.label_start] == -100).all()
            count += 1
    assert count == 12


def test_a_pool_with_lean_rows_admitted_before_r1_raises_in_the_record_format():
    tokenizer, formatter = _think()
    with pytest.raises(ValueError, match="16.9.jsonl:1: Lean row has no 'response'.*R-1.*re-admit"):
        ToolRecordPool(tvfx.REAL_POOL, tokenizer, eos_token_id=0, record_format=formatter.record_format)


def test_a_python_row_without_response_raises_with_the_pool_path(tmp_path):
    rows = [dict(row) for row in tvfx.real_rows("2.3")]
    del rows[3]["response"]
    with pytest.raises(ValueError, match=r"2\.3\.jsonl:4: Python row has no 'response'.*re-admit"):
        _think_pool(tmp_path, rows)
    # the tag format needs it too: the pool carries the response in every format
    with pytest.raises(ValueError, match="no 'response'"):
        ToolRecordPool(tmp_path / "pool", tvfx.tool_tokenizer(), eos_token_id=0)


def test_a_response_whose_tokens_straddle_its_edge_raises(tmp_path):
    rows = [dict(row) for row in tvfx.real_rows("2.3")]
    # SmolLM2 merges the framing newline with a leading space into one token ("\n "), which
    # would put a character outside the response under the answer weight.
    rows[0]["response"] = " " + rows[0]["response"]
    with pytest.raises(ValueError, match="2\\.3\\.jsonl:1: the answer tokens cover .* straddles"):
        _think_pool(tmp_path, rows)


def test_tool_rows_weigh_their_response_at_tool_answer_weight(tmp_path):
    pool, tokenizer, _ = _think_pool(tmp_path)
    row = pool.rows("2.3")[0]
    record = pool.make_record(row, stage="2.3", category="current")
    labels = align_causal_labels(record["labels"].unsqueeze(0))
    mask = align_causal_answer_mask(record["answer_mask"].unsqueeze(0))
    valid = labels != -100
    tool = torch.ones(1, dtype=torch.bool)
    # Spec 03 R-7: by default the response weighs answer_weight; everything else weighs 1.
    full = AnswerTokenWeighter(tokenizer, answer_weight=10.0, answer_span="offsets")
    weights = full.get_weights_for_batch(None, labels, tool_rows=tool, answer_mask=mask)
    assert torch.equal(weights[mask & valid], torch.full_like(weights[mask & valid], 10.0))
    assert torch.equal(weights[~mask & valid], torch.ones_like(weights[~mask & valid]))
    tripled = AnswerTokenWeighter(tokenizer, answer_weight=10.0, tool_answer_weight=3.0, answer_span="offsets")
    weights = tripled.get_weights_for_batch(None, labels, tool_rows=tool, answer_mask=mask)
    assert torch.equal(weights[mask & valid], torch.full_like(weights[mask & valid], 3.0))
    assert int((mask & valid).sum()) >= 1


def test_tool_pool_refuses_rows_whose_fields_do_not_rebuild_the_record(tmp_path):
    rows = [dict(row) for row in tvfx.real_rows("2.3")]
    rows[0]["body"] = rows[0]["body"] + "  # edited"
    with pytest.raises(ValueError, match="rebuild the admitted record"):
        _think_pool(tmp_path, rows)


def test_tool_pool_refuses_a_tokenizer_without_the_record_tokens():
    tokenizer = tvfx.tool_tokenizer()
    with pytest.raises(ValueError, match="need"):
        ToolRecordPool(tvfx.REAL_POOL, tokenizer, eos_token_id=0, record_format=THINK.bind(EOS))


def test_collate_pads_the_answer_mask_and_requires_it():
    def record(n, answer):
        ids = torch.arange(1, n + 1)
        mask = torch.zeros(n, dtype=torch.bool)
        mask[answer] = True
        return {"input_ids": ids, "attention_mask": torch.ones(n, dtype=torch.long), "labels": ids.clone(),
                "answer_mask": mask, "category": "current", "stage": "2.3", "problem_type": "p",
                "source_name": "olympiad", "source_role": "current"}

    batch = collate_records([record(5, [3]), record(8, [5, 6])], pad_token_id=0, length_quantum=4, answer_spans=True)
    assert batch["answer_mask"].tolist() == [
        [False, False, False, True, False, False, False, False],
        [False, False, False, False, False, True, True, False],
    ]
    plain = collate_records([record(5, [3])], pad_token_id=0)
    assert "answer_mask" not in plain
    missing = record(5, [3])
    del missing["answer_mask"]
    with pytest.raises(ValueError, match="no answer_mask"):
        collate_records([missing], pad_token_id=0, answer_spans=True)


# ---------------------------------------------------------------------------
# Grader
# ---------------------------------------------------------------------------


def test_grader_reads_the_last_boxed_span():
    generated = [
        "<think>\nx\n</think>\n\\boxed{\\frac{7}{8}}<|endoftext|>",
        "<think>\nx\n</think>\n\\boxed{\\frac{7}{9}}<|endoftext|>",
        "<think>\nno answer\n</think>\n<|endoftext|>",
        "<tool_call>python\nprint({1, 2})\n</tool_call>\n\\boxed{{1, 2}}<|endoftext|>",
    ]
    gold = ["\\frac{7}{8}", "\\frac{7}{8}", "1", "{1, 2}"]
    result = compute_aime_accuracy(generated, gold, answer_extractor=extract_answer_from_boxed)
    assert result["per_sample_correct"] == [1.0, 0.0, 0.0, 1.0]
    assert result["extracted_answers"] == ["\\frac{7}{8}", "\\frac{7}{9}", None, "{1, 2}"]
    assert result["num_malformed"] == 1
    tags = compute_aime_accuracy(["<|A|>\n5\n<|/A|>"], ["5"])
    assert tags["per_sample_correct"] == [1.0]


def test_normalize_answer_reads_nested_boxed_content():
    assert normalize_answer("\\boxed{\\frac{1}{2}}") == "1/2"
    assert normalize_answer("\\boxed{\\frac{1}{2}}") == normalize_answer("\\frac{1}{2}")
    assert normalize_answer("\\boxed{42}") == "42"


# ---------------------------------------------------------------------------
# Embedding resize (mean of existing rows)
# ---------------------------------------------------------------------------


@pytest.mark.parametrize("tied", [True, False])
def test_resize_keeps_old_rows_and_starts_new_rows_at_the_mean(tied):
    from transformers import LlamaConfig, LlamaForCausalLM

    from olympiad_data.vocab.embedding_resize import resize_token_embeddings_mean

    torch.manual_seed(0)
    config = LlamaConfig(vocab_size=64, hidden_size=16, intermediate_size=32, num_hidden_layers=1,
                         num_attention_heads=2, num_key_value_heads=2, tie_word_embeddings=tied)
    model = LlamaForCausalLM(config).eval()
    old_embed = model.get_input_embeddings().weight.detach().clone()
    old_head = model.get_output_embeddings().weight.detach().clone()
    ids = torch.randint(0, 64, (2, 7))
    with torch.no_grad():
        before = model(ids).logits
    facts = resize_token_embeddings_mean(model, 68)
    assert facts == {"old_rows": 64, "new_rows": 68, "new_ids": [64, 65, 66, 67], "tied_head": tied, "init": "mean", "scale": 1.0}
    embed = model.get_input_embeddings().weight
    head = model.get_output_embeddings().weight
    assert torch.equal(embed[:64], old_embed)
    assert torch.equal(embed[64:], old_embed.mean(dim=0, keepdim=True).expand(4, -1))
    assert torch.equal(head[:64], old_head)
    assert torch.equal(head[64:], old_head.mean(dim=0, keepdim=True).expand(4, -1))
    assert (head.data_ptr() == embed.data_ptr()) == tied
    with torch.no_grad():
        after = model(ids).logits
    assert torch.equal(after[..., :64], before)
