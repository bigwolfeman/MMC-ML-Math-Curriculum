"""
Olympiad-AI Model Infrastructure.

This module provides a unified interface for creating and managing
model architectures for the Olympiad curriculum training system.

Components:
    OlympiadModel: Protocol defining the interface any model must implement
    ModelRegistry: Central registry for model factories

Available Models:
    blueberry: Minimal dense LLM with Squared ReLU and GQA
    morph_seed: Non-looped MORPH seed (quantized) for the seed-growth plan
    hf_causal_lm: a pretrained HF causal LM from the local cache (SmolLM2,
        Spec 02), vocabulary grown for the record tokens, all weights trained

Shared building blocks:
    norms.RMSNorm: used by blueberry

Example:
    >>> from models import ModelRegistry, OlympiadModel
    >>>
    >>> # List available models
    >>> print(ModelRegistry.list_models())
    ['blueberry', 'morph_seed']
    >>>
    >>> # Create a model
    >>> model = ModelRegistry.create(
    ...     "blueberry",
    ...     vocab_size=50000,
    ...     d_model=768,
    ...     n_heads=12,
    ...     n_layers=12,
    ...     device="cuda",
    ... )
    >>>
    >>> # Verify protocol compliance
    >>> isinstance(model, OlympiadModel)  # True
    >>> model.hidden_size  # 768
    >>> model.vocab_size   # 50000
"""

from .base import OlympiadModel
from .registry import ModelRegistry

# Import wrappers to register models with ModelRegistry
# These imports must happen after ModelRegistry is defined
from .blueberry import BlueberryWrapper, create_blueberry
from .hf_causal_lm import HFCausalLMWrapper, create_hf_causal_lm

# Import MorphSeed to trigger ModelRegistry registration ("morph_seed").
# Depends on the external `morph` package (editable install from the MORPH
# repo) — soft-fail with a warning so the rest of the registry stays usable.
try:
    from .morph_seed import MorphSeedWrapper, create_morph_seed
except ImportError as _morph_err:
    import warnings
    warnings.warn(
        f"morph_seed model unavailable (is the `morph` package installed?): {_morph_err}",
        ImportWarning,
    )
    MorphSeedWrapper = None
    create_morph_seed = None

__all__ = [
    "OlympiadModel",
    "ModelRegistry",
    "BlueberryWrapper",
    "HFCausalLMWrapper",
    "create_hf_causal_lm",
    "MorphSeedWrapper",
    "create_morph_seed",
]
