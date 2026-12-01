"""
Shared fixtures and pytest configuration for training tests.

This conftest provides:
- Custom pytest markers (gpu, slow, pipeline)
- Auto-skip for GPU tests when CUDA is unavailable
- Lightweight model/batch fixtures for fast unit tests
- A real_config fixture loading the actual olympiad_120m.yaml
- A tmp_checkpoint_dir fixture for checkpoint-related tests
"""

import sys
from pathlib import Path

import pytest
import torch

# ---------------------------------------------------------------------------
# Make src/ importable regardless of how pytest is invoked
# ---------------------------------------------------------------------------
_SRC = Path(__file__).parent.parent.parent / "src"
if str(_SRC) not in sys.path:
    sys.path.insert(0, str(_SRC))


# ===========================================================================
# Marker registration
# ===========================================================================


def pytest_configure(config):
    config.addinivalue_line("markers", "gpu: requires CUDA GPU")
    config.addinivalue_line("markers", "slow: takes >30 seconds")
    config.addinivalue_line("markers", "pipeline: full pipeline test")


def pytest_collection_modifyitems(config, items):
    """Auto-skip gpu-marked tests when no CUDA device is available."""
    if not torch.cuda.is_available():
        skip_gpu = pytest.mark.skip(reason="No CUDA GPU available")
        for item in items:
            if "gpu" in item.keywords:
                item.add_marker(skip_gpu)


# ===========================================================================
# Config / YAML fixtures
# ===========================================================================


@pytest.fixture(scope="session")
def real_config():
    """
    Load the actual configs/olympiad_120m.yaml as a plain dict.

    Scope is session-level because loading YAML is essentially free and the
    dict is immutable — tests should not mutate it.
    """
    import yaml

    config_path = Path(__file__).parent.parent.parent / "configs" / "olympiad_120m.yaml"
    with config_path.open() as fh:
        return yaml.safe_load(fh)


@pytest.fixture(scope="session")
def small_config():
    """
    A minimal model config dict compatible with ModelRegistry.create("blueberry", ...).

    Values are chosen to be tiny so models build in milliseconds on CPU:
    - d_model=64 (divisible by n_heads=2 and n_kv_heads=1)
    - n_layers=2  (two layers is enough to exercise all paths)
    - d_ff=128    (2× d_model)
    - vocab_size=1024 (well below real 49169, keeps embedding table tiny)
    - max_seq_len=64
    """
    return {
        "d_model": 64,
        "n_heads": 2,
        "n_kv_heads": 1,
        "n_layers": 2,
        "d_ff": 128,
        "vocab_size": 1024,
        "max_seq_len": 64,
        "dropout": 0.0,
    }


# ===========================================================================
# Model fixtures
# ===========================================================================


@pytest.fixture(scope="session")
def small_model(small_config):
    """
    Small blueberry model on CPU.

    Created once per session because construction is cheap and all CPU tests
    can share it safely (no in-place state mutation from normal forward passes).
    """
    # Importing here so import errors surface as fixture errors, not collection errors
    from models import ModelRegistry

    model = ModelRegistry.create(
        "blueberry",
        device="cpu",
        **small_config,
    )
    model.eval()
    return model


@pytest.fixture(scope="function")
def small_model_gpu(small_config):
    """
    Small blueberry model on CUDA.

    Function-scoped because GPU tests may modify model state (e.g. grad tests,
    optimizer steps).  Each test gets a fresh instance.

    Tests using this fixture should be decorated with @pytest.mark.gpu so they
    are auto-skipped when no CUDA device is available.
    """
    if not torch.cuda.is_available():
        pytest.skip("No CUDA GPU available")

    from models import ModelRegistry

    model = ModelRegistry.create(
        "blueberry",
        device="cuda",
        **small_config,
    )
    model.eval()
    return model


# ===========================================================================
# Batch fixtures
# ===========================================================================


@pytest.fixture(scope="session")
def training_batch():
    """
    A deterministic fake TrainingBatch on CPU.

    Batch shape: [4, 32] with vocab_size=1024.
    Uses a fixed seed so tests are reproducible.
    """
    from olympiad_data.training.teacher_forcing import TrainingBatch

    rng = torch.Generator()
    rng.manual_seed(42)

    B, T, V = 4, 32, 1024
    input_ids = torch.randint(0, V, (B, T), generator=rng)
    target_ids = torch.randint(0, V, (B, T), generator=rng)
    attention_mask = torch.ones(B, T, dtype=torch.long)

    return TrainingBatch(
        input_ids=input_ids,
        target_ids=target_ids,
        attention_mask=attention_mask,
    )


@pytest.fixture(scope="function")
def training_batch_gpu(training_batch):
    """
    Same TrainingBatch moved to CUDA.

    Function-scoped to avoid cross-test CUDA memory surprises.
    Returns a new TrainingBatch with tensors on the GPU.

    Tests using this fixture should be decorated with @pytest.mark.gpu.
    """
    if not torch.cuda.is_available():
        pytest.skip("No CUDA GPU available")
    from olympiad_data.training.teacher_forcing import TrainingBatch

    return TrainingBatch(
        input_ids=training_batch.input_ids.cuda(),
        target_ids=training_batch.target_ids.cuda(),
        attention_mask=(
            training_batch.attention_mask.cuda()
            if training_batch.attention_mask is not None
            else None
        ),
    )


# ===========================================================================
# Tokenizer fixture
# ===========================================================================


@pytest.fixture(scope="session")
def tokenizer():
    """
    Real MaskedTokenizer wrapping the StarCoder2 base tokenizer.

    Downloading the tokenizer the first time takes a few seconds; subsequent
    runs hit the HuggingFace cache (~instant).  Session-scoped because the
    tokenizer object is immutable after construction.

    If the tokenizer cannot be loaded (e.g. no internet, missing HF cache),
    the fixture is skipped rather than failing the whole session.
    """
    try:
        from olympiad_data.core.tokenizer import create_masked_tokenizer

        tok = create_masked_tokenizer("bigcode/starcoder2-15b")
        return tok
    except Exception as exc:
        pytest.skip(f"Could not load StarCoder2 tokenizer: {exc}")


# ===========================================================================
# Checkpoint directory fixture
# ===========================================================================


@pytest.fixture()
def tmp_checkpoint_dir(tmp_path: Path) -> Path:
    """
    Temporary directory scoped to the requesting test.

    Uses pytest's built-in tmp_path (unique per test, cleaned up automatically).
    Subdirectory 'checkpoints/' is created inside so tests can write
    checkpoint files without collisions.
    """
    ckpt_dir = tmp_path / "checkpoints"
    ckpt_dir.mkdir()
    return ckpt_dir
