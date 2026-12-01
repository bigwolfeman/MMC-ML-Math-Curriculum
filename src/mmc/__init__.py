"""
mmc - Synthetic mathematics training data generator.

A Python library for generating synthetic mathematics training data with:
- Parametric problem generation (infinite variations)
- Synthetic reasoning traces (scratch pad)
- Word spinning for NLP robustness
- Progressive tokenizer masking
- LaTeX-formatted output

Target: seeding math ability in small models, from arithmetic to competition proofs and university topics.

Core Pipeline:
    Problem -> SpunProblem -> FormattedProblem -> TokenizedProblem

Key Features:
    - Immutable data types (frozen dataclasses)
    - Type-safe with comprehensive type hints
    - Configurable special tokens for training
    - Support for 11 curriculum stages
    - 7 mathematical domains

Example:
    >>> from mmc import (
    ...     Domain,
    ...     Problem,
    ...     ReasoningStep,
    ...     SpunProblem,
    ...     ProblemFormatter,
    ...     TokenConfig,
    ...     SPECIAL_TOKENS,
    ... )
    >>> # Create a problem
    >>> step = ReasoningStep(content="$7 + 5 = 12$")
    >>> problem = Problem(
    ...     question_template="{{COMPUTE_QUERY}} $7 + 5$?",
    ...     steps=(step,),
    ...     answer="12",
    ...     stage=1,
    ...     domain=Domain.ARITHMETIC,
    ...     problem_type="addition",
    ...     difficulty=0.3,
    ... )
    >>> # Create formatter and format problem
    >>> formatter = ProblemFormatter()
    >>> spun = SpunProblem(
    ...     question="Calculate $7 + 5$?",
    ...     steps=problem.steps,
    ...     answer="12",
    ...     original=problem,
    ... )
    >>> formatted = formatter.format(spun)
    >>> print(formatted.text)
    Calculate $7 + 5$?
    <|S|>
    <|0|> $7 + 5 = 12$
    <|/S|>
    <|A|>
    12
    <|/A|>
"""

from mmc import legacy_names as _legacy_names

_legacy_names.install()  # pre-rename checkpoints pickle `olympiad_data.*`


__version__ = "0.1.0"
__author__ = "MMC Team"

from mmc.core import (
    # Data types
    Domain,
    ReasoningStep,
    Problem,
    SpunProblem,
    FormattedProblem,
    TokenizedProblem,
    GenerationStats,
    VerificationResult,
    StepVerification,
    ProblemMetadata,
    # Tokens
    TokenConfig,
    SPECIAL_TOKENS,
    STRUCTURE_TOKENS,
    CONTROL_TOKENS,
    STEP_TOKENS,
    MAX_STEPS,
    STEP_TOKEN_COUNT,
    get_all_special_tokens,
    get_tier_0_tokens,
    is_special_token,
    is_step_token,
    parse_step_number,
    # Formatting
    ProblemFormatter,
    create_training_mask,
)

# Dataset exports - import conditionally to avoid circular imports
# and allow usage without torch installed
try:
    from mmc.datasets import (
        SyntheticMathDataset,
        create_training_dataset,
        MaskedTokenizer,
        math_collate_fn,
        create_collate_fn,
    )
    _DATASETS_AVAILABLE = True
except ImportError:
    _DATASETS_AVAILABLE = False

# Curriculum exports
try:
    from mmc.curriculum import (
        CurriculumMixer,
        CurriculumState,
        StageConfig,
        STAGE_CONFIGS,
        get_stage_config,
    )
    _CURRICULUM_AVAILABLE = True
except ImportError:
    _CURRICULUM_AVAILABLE = False

__all__ = [
    # Package metadata
    "__version__",
    "__author__",
    # Data types
    "Domain",
    "ReasoningStep",
    "Problem",
    "SpunProblem",
    "FormattedProblem",
    "TokenizedProblem",
    "GenerationStats",
    "VerificationResult",
    "StepVerification",
    "ProblemMetadata",
    # Tokens
    "TokenConfig",
    "SPECIAL_TOKENS",
    "STRUCTURE_TOKENS",
    "CONTROL_TOKENS",
    "STEP_TOKENS",
    "MAX_STEPS",
    "STEP_TOKEN_COUNT",
    "get_all_special_tokens",
    "get_tier_0_tokens",
    "is_special_token",
    "is_step_token",
    "parse_step_number",
    # Formatting
    "ProblemFormatter",
    "create_training_mask",
]

# Add dataset exports if available
if _DATASETS_AVAILABLE:
    __all__.extend([
        "SyntheticMathDataset",
        "create_training_dataset",
        "MaskedTokenizer",
        "math_collate_fn",
        "create_collate_fn",
    ])

# Add curriculum exports if available
if _CURRICULUM_AVAILABLE:
    __all__.extend([
        "CurriculumMixer",
        "CurriculumState",
        "StageConfig",
        "STAGE_CONFIGS",
        "get_stage_config",
    ])
