from __future__ import annotations

import json
from pathlib import Path

import numpy as np
import pytest
import yaml
from hydra import compose, initialize_config_dir

from olympiad_data.rl import train_entrypoint
from olympiad_data.rl.model_adapter import _load_checkpoint_state_dict_with_key


VOCAB_MAP_DIR = Path("data/vocab_map/v3")
CHECKPOINT_PATH = Path(
    "checkpoints/morph_seed_512_math/final_step_618453_v3nlp_vc13697.migrated.pt"
)

pytestmark = pytest.mark.skipif(
    not (CHECKPOINT_PATH.is_file() and VOCAB_MAP_DIR.is_dir()),
    reason="MORPH seed v3 checkpoint or vocab map is not on disk",
)


SOURCE_DERIVED_MODEL_FIELDS = (
    "d_model",
    "n_heads",
    "n_kv_heads",
    "d_ff",
    "max_seq_len",
    "window_size",
    "n_prelude",
    "n_coda",
    "n_core",
    "channel_dims",
    "compression",
    "csa_compress_ratio",
    "csa_top_k",
    "hca_compress_ratio",
    "lorentz_fraction",
    "bigram_hash_vocab",
    "retention",
    "retention_heads",
    "ternary",
    "ternary_scope",
    "ternary_scale_group",
    "embed_quant",
    "attn_proj_quant",
    "use_kernels",
    "compile_mode",
    "seq_pad_multiple",
    "dropout",
)


def _compose(config_name: str) -> dict:
    config_dir = Path.cwd() / "configs" / "rl"
    with initialize_config_dir(version_base=None, config_dir=str(config_dir)):
        cfg = compose(config_name=config_name)
    return train_entrypoint.config_to_plain_dict(cfg)


def _load_yaml(path: Path) -> dict:
    with path.open("r", encoding="utf-8") as handle:
        loaded = yaml.safe_load(handle)
    assert isinstance(loaded, dict)
    return loaded


def test_morph_seed_smoke_config_derives_structural_kwargs_from_current_training_config():
    smoke = _compose("morph_seed_direct_answer_smoke")
    source = _load_yaml(Path("configs/morph_seed_512_math.yaml"))
    source_model = source["model"]
    kwargs = smoke["model"]["kwargs"]

    for field in SOURCE_DERIVED_MODEL_FIELDS:
        assert kwargs[field] == source_model[field], field

    assert smoke["model"]["registry_name"] == "morph_seed"
    assert smoke["model"]["model_kind"] == "torch_state_dict"
    assert Path(smoke["model"]["checkpoint_path"]) == CHECKPOINT_PATH
    assert smoke["model"]["checkpoint_state_key"] == "generator_state_dict"
    assert smoke["model"]["strict"] is True
    assert smoke["model"]["tokenizer"] == {
        "base": source["tokenizer"]["base"],
        "format_mode": "structured",
        "vocab_map": source["tokenizer"]["vocab_map"],
        "masked": False,
    }
    assert "n_persistent" not in kwargs
    assert "use_neural_memory" not in kwargs
    assert "titans_variant" not in kwargs


def test_morph_seed_registry_and_config_shape_gate():
    from models import ModelRegistry
    from models.morph_seed import MorphSeedConfig

    smoke = _compose("morph_seed_reflect_retry_smoke")
    kwargs = smoke["model"]["kwargs"]

    assert "morph_seed" in ModelRegistry.list_models()
    config = MorphSeedConfig(**kwargs)
    assert config.d_model == 512
    assert config.n_layers_total == 8
    assert config.channel_dims == (256, 160, 96)
    assert config.head_dim == 64


def test_morph_seed_checkpoint_and_vocab_map_shape_gate():
    smoke = _compose("morph_seed_direct_answer_smoke")
    kwargs = smoke["model"]["kwargs"]
    vocab_meta = json.loads((VOCAB_MAP_DIR / "meta.json").read_text(encoding="utf-8"))
    compact_to_full = np.load(VOCAB_MAP_DIR / "compact_to_full.i32.npy")
    full_to_compact = np.load(VOCAB_MAP_DIR / "full_to_compact.i32.npy")

    assert kwargs["vocab_size"] == vocab_meta["compact_vocab_size"] == len(compact_to_full)
    assert vocab_meta["full_vocab_size"] == len(full_to_compact)

    state_dict = _load_checkpoint_state_dict_with_key(
        CHECKPOINT_PATH,
        smoke["model"]["checkpoint_state_key"],
    )
    embed_key = "model.embed.hybrid.euc_embed.parametrizations.weight.original"
    lorentz_key = "model.embed.hybrid.lor_embed.space_embed.weight"

    assert len(state_dict) > 300
    assert embed_key in state_dict
    assert lorentz_key in state_dict
    assert tuple(state_dict[embed_key].shape) == (kwargs["vocab_size"], 384)
    assert tuple(state_dict[lorentz_key].shape) == (kwargs["vocab_size"], 128)
