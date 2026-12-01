"""
MORPH seed model for Olympiad-AI.

A small (~10-20M) non-looped MORPH-architecture "seed" (4 prelude + 4 coda,
d=256, core silent) trained on the Olympiad curriculum, later transplanted
function-preservingly into the MORPH cloud target. Design record:
.agents/notes/archived/ai-notes/07-01-2026/MORPH-Seed-Growth/{Spec.md, Changes.md}.

Components:
    - MorphSeedConfig: pinned seed architecture (defaults ARE the seed)
    - MorphSeedWrapper: OlympiadModel-compliant wrapper around MORPHTransformer
    - create_morph_seed: registry factory ("morph_seed")

Requires the `morph` package (installed editable from the MORPH repo).
"""

from .morph_seed_config import MorphSeedConfig
from .morph_seed_wrapper import MorphSeedWrapper, create_morph_seed

__all__ = [
    "MorphSeedConfig",
    "MorphSeedWrapper",
    "create_morph_seed",
]
