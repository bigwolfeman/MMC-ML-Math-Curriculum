import pytest
import random


def pytest_configure(config):
    config.addinivalue_line("markers", "slow: takes >30 seconds; some also need an opt-in environment variable")

@pytest.fixture
def deterministic_rng():
    """Create a deterministic RNG for reproducible tests."""
    def _make_rng(seed: int = 42) -> random.Random:
        return random.Random(seed)
    return _make_rng

@pytest.fixture
def rng():
    """Default RNG with seed 42."""
    return random.Random(42)
