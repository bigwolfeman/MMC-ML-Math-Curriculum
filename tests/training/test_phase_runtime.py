"""Runtime pieces of the phased SmolLM2 curriculum.

- hydra_runtime + phase_runtime: a phased curriculum has no Stage 1, takes its
  tool pool and web text from the curriculum, and refuses the settings that
  would silently do something else.
- heldout_token_nll: the number loss graduation compares to the threshold.
- the stage outcome ledger a step cap writes.
"""
from __future__ import annotations

import json
from copy import deepcopy
from pathlib import Path

import pytest
import torch
import torch.nn.functional as F
from hydra import compose, initialize_config_dir

from olympiad_data.datasets.tool_variants import ToolVariantConfig
from olympiad_data.runs.outcomes import read_stage_outcomes, record_stage_outcome
from olympiad_data.training.heldout import heldout_token_nll
from olympiad_data.training.hydra_runtime import (
    flatten_training_config,
    resolved_container,
    validate_resolved_training_config,
    validate_stage1_data,
)
from olympiad_data.training.phase_runtime import web_text_preflight

ROOT = Path(__file__).resolve().parents[2]


def _phased(name: str = "smollm2_staged_ideal") -> dict:
    with initialize_config_dir(version_base="1.3", config_dir=str(ROOT / "configs")):
        config = compose(
            config_name="train/morph_seed_512_math_v2",
            overrides=[f"curriculum={name}", "runtime.output_dir=/tmp/olympiad-phase-runtime-test"],
        )
    resolved = resolved_container(config)
    # The phased curriculum owns the web text and has no Stage 1 evaluator.
    resolved["data"]["children"] = []
    resolved["eval"]["enabled"] = False
    resolved["eval"]["token_milestones"] = []
    return resolved


def test_phased_config_flattens_without_stage1_and_with_its_pool_and_web_text():
    flat = flatten_training_config(_phased())
    for key in ("auxiliary_stage1_stage_id", "hierarchical_bundle_ids",
                "stage1_target_nonpad_tokens", "stage1_checkpoint_every_tokens",
                "stage1_milestone_eval"):
        assert key not in flat
    assert flat["tool_pool_dir"] == "data/tool_pool/spec03_b2-84"
    assert flat["tool_holdout_modulus"] == 10
    assert flat["tool_variant_per_stage"] is True
    assert flat["tool_variant_fraction"] == 0.0
    assert flat["tool_variant_missing_stage"] == "report"
    tool = ToolVariantConfig.from_flat_config(flat)
    assert tool.enabled and tool.per_stage and tool.holdout_modulus == 10
    assert flat["auxiliary_children"] == [{
        "name": "fineweb_edu", "role": "educational_prose",
        "path": "data/pretrain_mix_smollm2/fineweb_edu", "seed": 1108,
        "stage1_weight": 1.0, "post_stage1_weight": 1.0,
    }]


def test_practical_config_has_no_web_text():
    flat = flatten_training_config(_phased("smollm2_staged_practical"))
    assert flat["auxiliary_children"] == []
    assert flat["tool_variant_per_stage"] is True


@pytest.mark.parametrize(
    ("mutate", "match"),
    [
        (lambda c: c["data"].__setitem__("children", [{"name": "x"}]), "data.children must be empty"),
        (lambda c: c["eval"].__setitem__("enabled", True), "eval.enabled must be false"),
        (lambda c: c["curriculum"]["post_stage1"].__setitem__("tool_variant_fraction", 0.2), "tool_variant_fraction must be 0"),
        (lambda c: c["curriculum"].__setitem__("stage1", {"stage_id": "bundle.stage1_joint_prior_v1"}), "no Stage 1"),
        (lambda c: c["curriculum"].__setitem__("web_text", None), "curriculum.web_text has no children"),
    ],
)
def test_phased_config_rejects_settings_that_would_do_something_else(mutate, match):
    config = deepcopy(_phased())
    mutate(config)
    with pytest.raises(ValueError, match=match):
        validate_resolved_training_config(config)


def test_web_text_preflight_refuses_starcoder2_shards_and_names_the_missing_one(tmp_path):
    config = _phased()
    problems = web_text_preflight(config["curriculum"], project_root=ROOT)
    assert problems == [f"fineweb_edu: no shard at {ROOT / 'data/pretrain_mix_smollm2/fineweb_edu'}"]
    # The StarCoder2 shard of the same corpus: same vocabulary size, other ids.
    starcoder = ROOT / "data" / "pretrain_mix" / "fineweb_edu" / "meta.json"
    if not starcoder.is_file():
        pytest.skip("data/pretrain_mix/fineweb_edu is not on this machine")
    config["curriculum"]["web_text"]["children"][0]["path"] = "data/pretrain_mix/fineweb_edu"
    (problem,) = web_text_preflight(config["curriculum"], project_root=ROOT)
    assert "'bigcode/starcoder2-7b'" in problem and "'HuggingFaceTB/SmolLM2-135M'" in problem
    with pytest.raises(ValueError, match="tokenized with 'bigcode/starcoder2-7b'"):
        validate_stage1_data(config, project_root=ROOT)


class _Toy(torch.nn.Module):
    def __init__(self, vocab: int = 11):
        super().__init__()
        torch.manual_seed(0)
        self.embed = torch.nn.Embedding(vocab, 8)
        self.head = torch.nn.Linear(8, vocab)
        self.dropout = torch.nn.Dropout(0.5)

    def forward(self, input_ids):
        return {"logits": self.head(self.dropout(self.embed(input_ids)))}


def test_heldout_token_nll_is_the_mean_next_token_nll_of_supervised_positions():
    model = _Toy()
    ids = torch.tensor([[1, 2, 3, 4, 5, 0, 0], [6, 7, 8, 9, 10, 1, 2]])
    mask = torch.tensor([[1, 1, 1, 1, 1, 0, 0], [1, 1, 1, 1, 1, 1, 1]])
    labels = ids.clone()
    labels[mask == 0] = -100
    labels[:, :2] = -100  # the question part
    model.train()
    value = heldout_token_nll(model, ids, labels, mask)
    assert model.training  # mode restored
    model.eval()
    with torch.no_grad():
        logits = model(ids)["logits"]
    target = torch.full_like(labels, -100)
    target[:, :-1] = labels[:, 1:]
    expected = F.cross_entropy(logits.reshape(-1, 11), target.reshape(-1), ignore_index=-100)
    assert value == pytest.approx(float(expected), rel=1e-6)
    # Deterministic (dropout off while scoring) and blind to padding content.
    padded = ids.clone()
    padded[0, 5:] = 9
    assert heldout_token_nll(model, padded, labels, mask) == pytest.approx(value, rel=1e-6)


def test_heldout_token_nll_refuses_a_batch_without_supervised_tokens():
    ids = torch.tensor([[1, 2, 3]])
    with pytest.raises(ValueError, match="no supervised token"):
        heldout_token_nll(_Toy(), ids, torch.full_like(ids, -100), torch.ones_like(ids))


def test_stage_outcome_ledger_appends_one_line_per_stage(tmp_path):
    record_stage_outcome(tmp_path, stage="2.1", outcome="not_graduated", step=20000,
                         reason="Timeout: 20000 steps in stage (limit: 20000)", metadata={"step": 20000})
    record_stage_outcome(tmp_path, stage="bundle.B.2.tool", outcome="graduated", step=20600,
                         reason="Loss 0.000900 below threshold 0.001000", metadata={"avg_loss": 0.0009})
    lines = read_stage_outcomes(tmp_path)
    assert [(line["stage"], line["outcome"]) for line in lines] == [
        ("2.1", "not_graduated"), ("bundle.B.2.tool", "graduated")
    ]
    assert json.loads((tmp_path / "stage_outcomes.jsonl").read_text().splitlines()[0])["step"] == 20000
    with pytest.raises(ValueError, match="outcome must be one of"):
        record_stage_outcome(tmp_path, stage="2.1", outcome="skipped", step=1, reason="x")
