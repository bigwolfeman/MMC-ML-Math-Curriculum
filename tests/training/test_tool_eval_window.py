"""The tool channel's evaluation window (Spec 02 §8.1, C-13; Spec 03 T-211).

``train_olympiad.run_tool_eval_window`` is the function the trainer calls at
every evaluation window. These tests drive it with replay models that emit a
fixed continuation for each prompt, through the trainer's own generation
paths (the padded canvas and the batch-1 reference loop), on a real 2-stage
pool (``fixtures/tool_pool_2a``: the admitted rows of stages 6.12.2 and 8.1
with seed <= 40, bytes unchanged, from ``ignored/spec03/2a_pool``), with the
real ``PyExecutor`` running every program.

The replay table is keyed by each row's prompt as TRAINING defines it: the ids
before the first supervised label of ``pool.make_record(row)``. It is built
without the code under test, so an eval prompt cut anywhere else finds no
continuation (or the wrong one) and the scores drop.
"""
from __future__ import annotations

import json
from dataclasses import replace
from pathlib import Path
from types import SimpleNamespace

import pytest
import torch
import torch.nn as nn

from olympiad_data.core.record_format import RecordFormatConfig
from olympiad_data.datasets.tool_variants import ToolRecordPool, ToolRow
from olympiad_data.training.tool_eval import (
    LEAN_NO_KERNEL,
    PARSE_FAIL_CODES,
    ToolEvalConfig,
    heldout_tool_eval_set,
)
from train_olympiad import run_tool_eval_window

POOL = Path(__file__).resolve().parent / "fixtures" / "tool_pool_2a"
SMOLLM2 = "HuggingFaceTB/SmolLM2-135M"
STAGES = ("6.12.2", "8.1")
HELDOUT = {"6.12.2": 6, "8.1": 4}  # rows whose split key is a multiple of 10 (`is_heldout_row`; W-ADM)


@pytest.fixture(scope="module")
def env():
    from olympiad_data.vocab import build_augmented_tokenizer

    tokenizer, formatter = build_augmented_tokenizer(
        tokenizer_name=SMOLLM2, record_format=RecordFormatConfig(mode="think_boxed"), local_files_only=True
    )
    pool = ToolRecordPool(POOL, tokenizer, eos_token_id=tokenizer.eos_token_id,
                          record_format=formatter.record_format, holdout_modulus=10)
    return SimpleNamespace(tokenizer=tokenizer, fmt=formatter.record_format, pool=pool)


@pytest.fixture(scope="module")
def executor():
    from olympiad_data.tool_records.pyexec import PyExecutor

    with PyExecutor(2) as ex:
        yield ex


def _admitted_rows() -> dict:
    rows = {}
    for path in sorted((POOL / "admitted").glob("*.jsonl")):
        for line in path.read_text(encoding="utf-8").splitlines():
            row = json.loads(line)
            rows[(row["stage"], row["lane"], row["seed"])] = row
    return rows


def _training_prompt(pool, row) -> tuple:
    """The ids training leaves unsupervised: everything before the first label."""
    labels = pool.make_record(row, stage=row.stage, category="current")["labels"]
    first = int((labels != -100).nonzero()[0])
    return tuple(row.input_ids[:first].tolist())


def _replay_table(env, *, response=None) -> dict:
    """prompt ids -> continuation ids for every held-out row: the admitted
    record itself, or the record with its response replaced by ``response``."""
    admitted = _admitted_rows()
    table = {}
    for stage in STAGES:
        for row in env.pool.heldout_rows(stage):
            prompt = _training_prompt(env.pool, row)
            if response is None:
                continuation = row.input_ids[len(prompt):].tolist()
            else:
                raw = admitted[(row.stage, row.lane, row.seed)]
                text = env.fmt.render_tool(raw["question"], raw["tool"], raw["body"], response).text
                ids = env.tokenizer(text, add_special_tokens=True)["input_ids"]
                assert tuple(ids[: len(prompt)]) == prompt
                continuation = ids[len(prompt):]
            assert table.setdefault(prompt, continuation) == continuation, "one prompt, two records"
    return table


class ReplayModel(nn.Module):
    """Greedy logits that replay ``table[prompt]`` after its prompt, then EOS.

    A row whose ids do not start with any known prompt gets EOS at once.
    ``padded=True`` declares ``right_padding_inert`` (true here: each position
    reads only the ids before it) and a context limit, which sends the trainer
    to the canvas path; otherwise it has no ``generate`` and the trainer runs
    the batch-1 reference loop.
    """

    def __init__(self, table: dict, vocab_size: int, eos_id: int, *, padded: bool) -> None:
        super().__init__()
        self.anchor = nn.Parameter(torch.zeros(1))
        self.table = {tuple(k): list(v) for k, v in table.items()}
        self.vocab = vocab_size
        self.eos = eos_id
        self.forward_calls = 0
        self.right_padding_inert = padded
        self.config = SimpleNamespace(max_seq_len=4096)

    def _next(self, ids: list) -> list:
        match = max((k for k in self.table if tuple(ids[: len(k)]) == k), key=len, default=None)
        out = [self.eos] * len(ids)
        if match is not None:
            cont = self.table[match]
            for t in range(len(match) - 1, len(ids)):
                j = t - len(match) + 1
                out[t] = cont[j] if j < len(cont) else self.eos
        return out

    def forward(self, input_ids, **kwargs):
        self.forward_calls += 1
        b, t = input_ids.shape
        logits = torch.zeros(b, t, self.vocab)
        for row in range(b):
            nxt = torch.tensor(self._next(input_ids[row].tolist()))
            logits[row, torch.arange(t), nxt] = 1.0
        return {"logits": logits}


def _window(env, executor, model, **cfg):
    config = ToolEvalConfig(**{"rows_per_stage": 128, "max_new_tokens": 256, "batch_size": 4, **cfg})
    return run_tool_eval_window(model, env.tokenizer, env.pool, env.fmt, executor, list(STAGES), config,
                                vocab_mask=None, use_amp=False)


@pytest.mark.parametrize("padded", [True, False], ids=["canvas", "per_prompt"])
def test_a_model_that_emits_the_gold_record_scores_one(env, executor, padded):
    table = _replay_table(env)
    model = ReplayModel(table, len(env.tokenizer), env.tokenizer.eos_token_id, padded=padded)
    window = _window(env, executor, model)
    m = window["metrics"]
    assert m["tool/eval_rows"] == sum(HELDOUT.values())
    for key in ("exec_acc", "pred_acc", "answer_acc"):
        assert m[f"tool/{key}"] == 1.0, (key, window["result"]["per_sample"])
        for stage in STAGES:
            assert m[f"tool/stage_{stage}/{key}"] == 1.0
    assert m["tool/malformed"] == 0 and m["tool/truncated"] == 0 and m["tool/skipped_lean"] == 0
    for stage in STAGES:
        assert m[f"tool/stage_{stage}/eval_rows"] == HELDOUT[stage]
    # The generation is the admitted record after its prompt, token for token.
    for item, text in zip(window["eval_set"].items, window["texts"]):
        row = next(r for r in env.pool.heldout_rows(item.stage) if (r.lane, r.seed) == (item.lane, item.seed))
        assert text == env.tokenizer.decode(row.input_ids[row.label_start:].tolist())
    assert model.training


@pytest.mark.parametrize("padded", [True, False], ids=["canvas", "per_prompt"])
def test_a_wrong_response_scores_zero_on_answer_and_pred_but_the_program_still_runs(env, executor, padded):
    table = _replay_table(env, response="not the output")
    model = ReplayModel(table, len(env.tokenizer), env.tokenizer.eos_token_id, padded=padded)
    m = _window(env, executor, model)["metrics"]
    assert m["tool/exec_acc"] == 1.0
    assert m["tool/pred_acc"] == 0.0 and m["tool/answer_acc"] == 0.0
    assert m["tool/malformed"] == 0


def test_a_model_that_emits_nothing_is_scored_malformed_not_skipped(env, executor):
    model = ReplayModel({}, len(env.tokenizer), env.tokenizer.eos_token_id, padded=True)
    m = _window(env, executor, model, rows_per_stage=2)["metrics"]
    assert m["tool/eval_rows"] == 4 and m["tool/malformed"] == 4
    assert m["tool/exec_acc"] == m["tool/pred_acc"] == m["tool/answer_acc"] == 0.0


def _broken(env, raw: dict, code: str) -> str:
    """The admitted record of ``raw`` broken the way ``code`` names (Spec 02 §3.4
    in the Spec 03 §3.1 shape, tool_eval.PARSE_FAIL_CODES)."""
    fmt, eos = env.fmt, env.tokenizer.eos_token
    text = fmt.render_tool(raw["question"], raw["tool"], raw["body"], raw["response"]).text
    call_line = fmt.function_line("python")
    if code == "channel_mismatch":
        return f"{raw['question']}\n<think>\n{raw['response']}\n</think>\n\\boxed{{{raw['response']}}}{eos}"
    if code == "no_answer":
        return text[: text.index(fmt.config.response_open)] + eos
    if code == "malformed_call":
        return text.replace(call_line, call_line.replace("=", " "), 1)
    if code == "wrong_tool":
        return text.replace(call_line, fmt.function_line("bash"), 1)
    if code == "special_in_body":
        return text.replace(raw["body"], raw["body"] + "  # " + fmt.think_close, 1)
    raise AssertionError(code)


def test_parse_failures_are_counted_per_code_overall_and_per_stage(env, executor):
    admitted = _admitted_rows()
    items = heldout_tool_eval_set(env.pool, STAGES, 128).items
    expected = {"": {code: 0 for code in PARSE_FAIL_CODES}}
    table = {}
    for index, item in enumerate(items):
        code = PARSE_FAIL_CODES[index % len(PARSE_FAIL_CODES)]
        raw = admitted[(item.stage, item.lane, item.seed)]
        ids = env.tokenizer(_broken(env, raw, code), add_special_tokens=True)["input_ids"]
        prompt = tuple(item.prompt_ids.tolist())
        assert tuple(ids[: len(prompt)]) == prompt
        table[prompt] = ids[len(prompt):]
        expected[""][code] += 1
        stage = expected.setdefault(f"stage_{item.stage}/", {c: 0 for c in PARSE_FAIL_CODES})
        stage[code] += 1
    model = ReplayModel(table, len(env.tokenizer), env.tokenizer.eos_token_id, padded=True)
    window = _window(env, executor, model)
    m = window["metrics"]
    assert [s.parse_fail for s in window["result"]["per_sample"]] == [
        PARSE_FAIL_CODES[i % len(PARSE_FAIL_CODES)] for i in range(len(items))]
    for prefix, counts in expected.items():
        for code in PARSE_FAIL_CODES:
            assert m[f"tool/{prefix}parse_fail/{code}"] == counts[code], (prefix, code)
        assert sum(m[f"tool/{prefix}parse_fail/{c}"] for c in PARSE_FAIL_CODES) == m[f"tool/{prefix}malformed"]
    assert m["tool/malformed"] == len(items) == 10
    assert m["tool/exec_acc"] == m["tool/pred_acc"] == m["tool/answer_acc"] == 0.0


def test_a_scored_window_logs_every_parse_fail_code_at_zero(env, executor):
    model = ReplayModel(_replay_table(env), len(env.tokenizer), env.tokenizer.eos_token_id, padded=True)
    m = _window(env, executor, model)["metrics"]
    for prefix in ["", *(f"stage_{s}/" for s in STAGES)]:
        assert [m[f"tool/{prefix}parse_fail/{c}"] for c in PARSE_FAIL_CODES] == [0.0] * len(PARSE_FAIL_CODES)


def test_the_generation_cap_never_cuts_a_gold_record(env, executor):
    model = ReplayModel({}, len(env.tokenizer), env.tokenizer.eos_token_id, padded=True)
    longest = max(item.gold_new_tokens for item in heldout_tool_eval_set(env.pool, STAGES, 128).items)
    with pytest.raises(ValueError, match=f"needs {longest} new tokens"):
        _window(env, executor, model, max_new_tokens=longest - 1)


def test_eval_prompts_are_the_training_prompts_and_rows_are_the_first_n(env):
    eval_set = heldout_tool_eval_set(env.pool, [*STAGES, "6.12.2", "2.1"], 5)
    assert [i.stage for i in eval_set.items] == ["6.12.2"] * 5 + ["8.1"] * 4
    for item in eval_set.items:
        rows = list(env.pool.heldout_rows(item.stage))
        position = next(i for i, r in enumerate(rows) if (r.lane, r.seed) == (item.lane, item.seed))
        assert position < 5
        row = rows[position]
        assert tuple(item.prompt_ids.tolist()) == _training_prompt(env.pool, row)
        assert item.gold_response == _admitted_rows()[(row.stage, row.lane, row.seed)]["response"]
        assert item.gold_new_tokens == row.length - len(item.prompt_ids)
    assert eval_set.skipped == {}


def _row(tool: str, seed: int, response) -> ToolRow:
    return ToolRow(input_ids=torch.arange(6), label_start=2, stage="9.9", lane="l", seed=seed, tool=tool,
                   response=response)


def test_lean_rows_are_skipped_with_a_count_never_scored():
    pool = SimpleNamespace(
        pool_dir="fake", holdout_modulus=10,
        has_heldout=lambda s: s == "9.9",
        heldout_rows=lambda s: [_row("lean", 10, None), _row("python", 20, "4"), _row("lean", 30, None),
                                _row("python", 40, "5")],
    )
    eval_set = heldout_tool_eval_set(pool, ["9.9"], 1)
    assert [(i.seed, i.gold_response) for i in eval_set.items] == [(20, "4")]
    assert eval_set.skipped == {"9.9": {LEAN_NO_KERNEL: 2}} and eval_set.num_skipped == 2
    from olympiad_data.training.tool_eval import tool_eval_metrics

    only_lean = replace(eval_set, items=())
    m = tool_eval_metrics(only_lean, None, [])
    assert m == {"tool/eval_rows": 0.0, "tool/skipped_lean": 2.0, "tool/stage_9.9/skipped_lean": 2.0}


def test_a_pool_without_heldout_rows_or_a_response_is_refused():
    no_split = SimpleNamespace(pool_dir="fake", holdout_modulus=None)
    with pytest.raises(ValueError, match="no holdout_modulus"):
        heldout_tool_eval_set(no_split, ["9.9"], 4)
    no_response = SimpleNamespace(pool_dir="fake", holdout_modulus=10, has_heldout=lambda s: True,
                                  heldout_rows=lambda s: [_row("python", 10, None)])
    with pytest.raises(ValueError, match="carries no admitted response"):
        heldout_tool_eval_set(no_response, ["9.9"], 4)


def test_tool_eval_config_reads_the_flat_keys_and_refuses_bad_values():
    cfg = ToolEvalConfig.from_flat_config({
        "tool_eval_enabled": False, "tool_eval_rows_per_stage": 7, "tool_eval_max_new_tokens": 99,
        "tool_eval_batch_size": 3, "tool_eval_executor_workers": 2, "tool_eval_executor_timeout_s": 4.5,
        "tool_eval_lean_host": "user@lean-box", "tool_eval_lean_cache": "/tmp/verdicts",
    })
    assert cfg.as_dict() == {"enabled": False, "rows_per_stage": 7, "max_new_tokens": 99, "batch_size": 3,
                             "lean_host": "user@lean-box", "lean_cache": "/tmp/verdicts", "executor_workers": 2,
                             "executor_timeout_s": 4.5}
    assert ToolEvalConfig.from_flat_config({}) == ToolEvalConfig()
    for key in ("rows_per_stage", "max_new_tokens", "batch_size", "executor_workers"):
        with pytest.raises(ValueError, match=key):
            ToolEvalConfig(**{key: 0})
    with pytest.raises(ValueError, match="timeout"):
        ToolEvalConfig(executor_timeout_s=0.0)


def test_the_trainer_yaml_declares_every_tool_eval_key_with_the_code_defaults():
    import yaml

    trainer = yaml.safe_load((Path(__file__).resolve().parents[2] / "configs/trainer/seed_bf16.yaml").read_text())
    assert ToolEvalConfig.from_flat_config(trainer) == ToolEvalConfig()
    declared = {k for k in trainer if k.startswith("tool_eval_")}
    assert declared == {f"tool_eval_{k}" for k in ToolEvalConfig().as_dict()}
