"""The Hydra trainer config reaches the runtime's token-budget batching switch."""
from __future__ import annotations

from pathlib import Path

from hydra import compose, initialize_config_dir

from olympiad_data.datasets.batching import DynamicBatchingConfig
from olympiad_data.training.hydra_runtime import flatten_training_config, resolved_container

ROOT = Path(__file__).resolve().parents[2]


def _flat(overrides):
    with initialize_config_dir(version_base="1.3", config_dir=str(ROOT / "configs")):
        config = compose(
            config_name="train/morph_seed_512_math_v2",
            overrides=["runtime.output_dir=/tmp/olympiad-stage1-test", *overrides],
        )
    return flatten_training_config(resolved_container(config))


def test_default_hydra_config_keeps_fixed_batching():
    parsed = DynamicBatchingConfig.from_mapping(_flat([])["dynamic_batching"])
    assert parsed.enabled is False
    # Declared values are the ones logged to wandb; they must parse cleanly.
    assert parsed.max_tokens == 64 * 512
    assert parsed.length_quantum == 256


def test_hydra_override_enables_token_budget_batching():
    flat = _flat(["trainer.dynamic_batching.enabled=true", "trainer.dynamic_batching.max_tokens=49152"])
    parsed = DynamicBatchingConfig.from_mapping(flat["dynamic_batching"])
    assert parsed.enabled is True and parsed.max_tokens == 49152
