"""Eager evaluation contract for the four-prelude MORPH Olympiad seed.

All operator, quantization, and width settings are inherited from the historical
4:0:4 d512 evaluator.  Only the topology changes: the production Olympiad seed
has four prelude blocks and no core or coda blocks.
"""
from __future__ import annotations

import importlib.util
from functools import lru_cache
from pathlib import Path


@lru_cache(maxsize=1)
def _base_module():
    path = Path(__file__).with_name("d512_math_seed.py")
    spec = importlib.util.spec_from_file_location("_d512_math_seed_8layer", path)
    if spec is None or spec.loader is None:
        raise ImportError(f"cannot import base d512 evaluation contract at {path}")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def target_config():
    config = _base_module().target_config()
    config.n_prelude = 4
    config.n_core = 0
    config.n_coda = 0
    return config


def apply_quant(model):
    return _base_module().apply_quant(model)
