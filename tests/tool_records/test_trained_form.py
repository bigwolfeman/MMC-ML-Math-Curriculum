"""Spec 03 T-210: token counts of the trained form, with the trainer's tokenizer.

* `trained_form.trained_tokenizer` is the tokenizer the trainer builds for a
  SmolLM2 think_boxed run: `train_olympiad.create_curriculum_training_system`
  calls `vocab.build_augmented_tokenizer(tokenizer_name=config["tokenizer_base"],
  format_mode=..., record_format=RecordFormatConfig.from_mapping(config["record_format"]))`,
  and the trainer's tool rows are the ids of `ToolRecordPool`. On real admitted
  rows, `trained_ids` equals those pool ids exactly.
* Admission writes `trained_tokens` (the length of the §3.1 render of
  question, tool, body and response) and `trained_over_512` on every admitted
  Python row, and the manifest counts them. The lane is 2.3, where the
  response (`1476`) differs from the guess (`1,476`), so a count of the wrong
  text fails here.
"""
from __future__ import annotations

import json

import pytest

from olympiad_data.core.record_format import RecordFormatConfig
from olympiad_data.tool_records import admission as A
from olympiad_data.tool_records import trained_form as TF

LANE = "2.3/multiplication_1_2_digit"


@pytest.fixture(scope="module")
def pool(tmp_path_factory):
    out = tmp_path_factory.mktemp("adm-trained") / "pool"
    assert A.main(["admit", "--bands", "2-2", "--seeds", "1-12", "--lanes", LANE, "--tools", "python",
                   "--out", str(out)]) == 0
    rows = [json.loads(line) for line in (out / "admitted" / "2.3.jsonl").read_text().splitlines()]
    manifest = json.loads((out / "manifest.json").read_text())
    return out, rows, manifest


def trainer_tokenizer():
    """The trainer's tokenizer call for a SmolLM2 think_boxed run, line for line
    (`train_olympiad.py`, section "1-2. Base tokenizer + record tokens"), with
    the flat keys `hydra_runtime.flatten_training_config` writes."""
    from olympiad_data.vocab import build_augmented_tokenizer

    config = {"tokenizer_base": "HuggingFaceTB/SmolLM2-135M", "record_format": {"mode": "think_boxed"}}
    record_format_config = RecordFormatConfig.from_mapping(config.get("record_format"))
    return build_augmented_tokenizer(
        tokenizer_name=config["tokenizer_base"], format_mode="structured", verbose=False,
        record_format=record_format_config, local_files_only=True,
    )


def test_the_model_config_names_the_trainer_base():
    assert TF.model_tokenizer_name() == "HuggingFaceTB/SmolLM2-135M"


def test_trained_ids_are_the_ids_the_trainer_feeds(pool):
    from olympiad_data.datasets.tool_variants import ToolRecordPool

    out, rows, _ = pool
    tok, formatter = trainer_tokenizer()
    ours, fmt = TF.trained_tokenizer()
    assert fmt == formatter.record_format
    assert len(ours) == len(tok) == 49156 and ours.get_vocab() == tok.get_vocab()
    fed = {(r.lane, r.seed): r.input_ids.tolist()
           for r in ToolRecordPool(out, tok, eos_token_id=tok.eos_token_id, record_format=formatter.record_format).rows("2.3")}
    assert len(fed) == len(rows) >= 5
    ids = TF.trained_ids(ours, fmt, [(r["question"], r["tool"], r["body"], r["response"]) for r in rows])
    for row, got in zip(rows, ids, strict=True):
        assert got == fed[(row["lane"], row["seed"])], row["seed"]
        assert got[-1] == tok.eos_token_id


def test_admission_writes_the_trained_count_of_the_response_render(pool):
    _, rows, manifest = pool
    tok, formatter = trainer_tokenizer()
    for row in rows:
        text = formatter.record_format.render_tool(row["question"], row["tool"], row["body"], row["response"]).text
        n = len(tok(text, add_special_tokens=True)["input_ids"])
        assert row["trained_tokens"] == n, (row["seed"], row["trained_tokens"], n)
        assert row["trained_over_512"] is (n > A.TOKEN_SOFT_CAP)
    # the stored tag form keeps its own count, in its own vocabulary
    assert all(isinstance(row["tokens"], int) for row in rows)
    assert any(row["trained_tokens"] != row["tokens"] for row in rows)
    # the response, not the guess: `1476` renders in fewer tokens than `1,476`
    assert any(row["response"] != row["guess"] for row in rows)
    assert manifest["trained_counted"] == len(rows)
    assert manifest["trained_over_512"] == sum(row["trained_over_512"] for row in rows)
    assert manifest["trained_tokenizer"] == "HuggingFaceTB/SmolLM2-135M"
    band = manifest["per_band"]["2"]
    assert band["trained_counted"] == len(rows) and band["trained_over_512"] == manifest["trained_over_512"]


def test_a_count_takes_the_tokenizer_and_its_format_together():
    tok, fmt = TF.trained_tokenizer()
    with pytest.raises(ValueError, match="together"):
        TF.trained_counts([("q", "python", "print(1)", "1")], tok, None)
    assert TF.trained_counts([]) == []


def test_the_trained_form_is_the_think_boxed_record():
    with pytest.raises(ValueError, match="think_boxed"):
        TF.trained_tokenizer(record_format=RecordFormatConfig())
