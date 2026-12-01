"""
olympiad_data.runs.loader
==========================

High-level API for loading run configurations with CLI override support.

This module provides:
- Config path resolution (find configs in standard locations)
- CLI override merging (override config values from command line)
- Argparse integration helpers

Functions:
    resolve_config_path: Find config file in standard locations
    load_run_config: Load RunConfig with optional CLI overrides
    merge_cli_overrides: Merge CLI args into config data dict
    add_run_arguments: Add run config arguments to argparse parser
    build_cli_overrides: Build override dict from argparse namespace
"""

from __future__ import annotations

import argparse
from pathlib import Path
from typing import Any, Dict, Optional

from .schema import RunConfig


__all__ = [
    "resolve_config_path",
    "load_run_config",
    "merge_cli_overrides",
    "add_run_arguments",
    "build_cli_overrides",
]


# =============================================================================
# Config Path Resolution
# =============================================================================

def resolve_config_path(
    name_or_path: str,
    search_paths: Optional[list[str | Path]] = None,
) -> Path:
    """
    Resolve run config path from name or path.

    Searches in the following locations (in order):
    1. Exact path if it exists
    2. Path with .yaml extension added (if not present)
    3. configs/runs/{name}.yaml
    4. configs/{name}.yaml
    5. Current directory {name}.yaml
    6. Custom search paths (if provided)

    Args:
        name_or_path: Config name (e.g., "stage2_debug") or file path
        search_paths: Additional directories to search (optional)

    Returns:
        Resolved Path object

    Raises:
        FileNotFoundError: If config file not found in any location

    Examples:
        >>> # Find by exact path
        >>> resolve_config_path("/path/to/config.yaml")
        Path("/path/to/config.yaml")

        >>> # Find by name in configs/runs/
        >>> resolve_config_path("stage2_debug")
        Path("configs/runs/stage2_debug.yaml")

        >>> # Find with custom search paths
        >>> resolve_config_path("my_config", search_paths=["./custom_configs"])
        Path("custom_configs/my_config.yaml")
    """
    # Build list of paths to try
    candidates = []

    # 1. Try as exact path
    direct_path = Path(name_or_path)
    candidates.append(direct_path)

    # 2. Try with .yaml extension if not present
    if not name_or_path.endswith(".yaml") and not name_or_path.endswith(".yml"):
        candidates.append(Path(f"{name_or_path}.yaml"))

    # 3. Try in configs/runs/
    configs_runs_path = Path("configs/runs") / f"{Path(name_or_path).stem}.yaml"
    candidates.append(configs_runs_path)

    # 4. Try in configs/
    configs_path = Path("configs") / f"{Path(name_or_path).stem}.yaml"
    candidates.append(configs_path)

    # 5. Try in current directory
    current_path = Path(f"{Path(name_or_path).stem}.yaml")
    candidates.append(current_path)

    # 6. Try custom search paths
    if search_paths:
        for search_dir in search_paths:
            search_dir = Path(search_dir)
            candidates.append(search_dir / f"{Path(name_or_path).stem}.yaml")

    # Check each candidate
    for candidate in candidates:
        if candidate.exists() and candidate.is_file():
            return candidate.resolve()

    # Build helpful error message
    tried_paths = "\n    - ".join(str(c) for c in candidates)

    # List available configs in standard locations
    available = []
    for location in [Path("configs/runs"), Path("configs"), Path(".")]:
        if location.exists() and location.is_dir():
            available.extend(p.stem for p in location.glob("*.yaml"))

    available_str = "\n    - ".join(sorted(set(available))) if available else "    (none)"

    raise FileNotFoundError(
        f"Run config not found: {name_or_path}\n"
        f"  Tried:\n"
        f"    - {tried_paths}\n"
        f"  Available configs:\n"
        f"    - {available_str}"
    )


# =============================================================================
# CLI Override Merging
# =============================================================================

def merge_cli_overrides(
    config_data: Dict[str, Any],
    overrides: Dict[str, Any],
) -> Dict[str, Any]:
    """
    Merge CLI overrides into config data dictionary.

    This modifies config_data in-place and also returns it for convenience.
    Only non-None override values are applied.

    Supported overrides:
    - batch_size: Override training batch size
    - learning_rate: Override learning rate
    - eval_every: Override evaluation frequency
    - start_stage: Slice stages starting from this stage
    - end_stage: Slice stages ending at this stage

    Args:
        config_data: Config dictionary (from YAML)
        overrides: Override dictionary (from CLI args)

    Returns:
        Modified config_data dictionary

    Examples:
        >>> config = {"name": "test", "batch_size": 32}
        >>> overrides = {"batch_size": 64, "learning_rate": 1e-4}
        >>> merge_cli_overrides(config, overrides)
        {"name": "test", "batch_size": 64, "learning_rate": 1e-4}
    """
    # Training parameter overrides
    for key in ["batch_size", "learning_rate", "eval_every"]:
        if key in overrides and overrides[key] is not None:
            config_data[key] = overrides[key]

    # Chain control overrides
    if overrides.get("epochs") is not None:
        config_data["epochs"] = overrides["epochs"]

    if overrides.get("next_config") is not None:
        config_data["next_config"] = overrides["next_config"]

    # --no-chain disables both epochs and next_config
    if overrides.get("no_chain"):
        config_data["epochs"] = 1
        config_data["next_config"] = None

    # Note: start_stage and end_stage are handled by RunConfig.slice_stages()
    # after loading, not here in the config data

    return config_data


# =============================================================================
# Config Loading
# =============================================================================

def load_run_config(
    name_or_path: str,
    overrides: Optional[Dict[str, Any]] = None,
    search_paths: Optional[list[str | Path]] = None,
    cli_args: Optional[argparse.Namespace] = None,
) -> RunConfig:
    """
    Load RunConfig from path/name with optional CLI overrides.

    This is the high-level API that combines:
    1. Config path resolution
    2. YAML loading
    3. CLI override merging
    4. RunConfig construction

    Args:
        name_or_path: Config name or file path
        overrides: Optional dictionary of CLI overrides
        search_paths: Additional directories to search for configs
        cli_args: Optional argparse Namespace (alternative to overrides dict)

    Returns:
        RunConfig instance with overrides applied

    Raises:
        FileNotFoundError: If config file not found
        ValueError/TypeError: If config is invalid

    Examples:
        >>> # Load by name
        >>> config = load_run_config("stage2_debug")

        >>> # Load with overrides dict
        >>> overrides = {"batch_size": 64, "learning_rate": 1e-4}
        >>> config = load_run_config("stage2_debug", overrides=overrides)

        >>> # Load with argparse namespace
        >>> args = parser.parse_args()
        >>> config = load_run_config("stage2_debug", cli_args=args)

        >>> # Load from custom location
        >>> config = load_run_config(
        ...     "my_config",
        ...     search_paths=["./custom_configs"]
        ... )
    """
    import yaml

    # Resolve path
    config_path = resolve_config_path(name_or_path, search_paths=search_paths)

    # Load YAML
    with open(config_path, "r") as f:
        config_data = yaml.safe_load(f)

    # Build overrides from cli_args if provided
    if cli_args is not None and overrides is None:
        overrides = build_cli_overrides(cli_args)

    # Apply CLI overrides if provided
    if overrides:
        config_data = merge_cli_overrides(config_data, overrides)

    # Construct RunConfig
    config = RunConfig.from_dict(config_data)

    return config


# =============================================================================
# Argparse Integration
# =============================================================================

def _parser_has_arg(parser: argparse.ArgumentParser, arg_name: str) -> bool:
    """Check if parser already has an argument with given name."""
    for action in parser._actions:
        if arg_name in action.option_strings:
            return True
    return False


def add_run_arguments(
    parser: argparse.ArgumentParser,
    include_overrides: bool = True,
) -> argparse.ArgumentParser:
    """
    Add run configuration arguments to argparse parser.

    This adds the following arguments (if not already present):
    - --run: Config name or path (optional, for run config mode)
    - --start-stage: Start from this stage
    - --end-stage: End at this stage

    If include_overrides is True, also adds (if not already present):
    - --batch-size: Override batch size
    - --learning-rate: Override learning rate
    - --eval-every: Override eval frequency

    Args:
        parser: ArgumentParser to add arguments to
        include_overrides: Whether to include training parameter overrides

    Returns:
        The modified parser (for chaining)

    Example:
        >>> parser = argparse.ArgumentParser()
        >>> add_run_arguments(parser)
        >>> args = parser.parse_args(["--run", "stage2_debug"])
    """
    # Core run argument (optional - train_olympiad.py may not always use run configs)
    if not _parser_has_arg(parser, "--run"):
        parser.add_argument(
            "--run",
            type=str,
            default=None,
            metavar="CONFIG",
            help="Run config name or path (e.g., 'stage2_debug' or 'configs/runs/custom.yaml')",
        )

    # Stage slicing arguments - only add if not present
    if not _parser_has_arg(parser, "--start-stage"):
        parser.add_argument(
            "--start-stage",
            type=str,
            metavar="STAGE_ID",
            help="Start from this stage (e.g., '2.5')",
        )

    if not _parser_has_arg(parser, "--end-stage"):
        parser.add_argument(
            "--end-stage",
            type=str,
            metavar="STAGE_ID",
            help="End at this stage (e.g., '2.10')",
        )

    # Training parameter overrides - only add if not present
    if include_overrides:
        if not _parser_has_arg(parser, "--batch-size"):
            parser.add_argument(
                "--batch-size",
                type=int,
                metavar="N",
                help="Override training batch size",
            )

        if not _parser_has_arg(parser, "--learning-rate"):
            parser.add_argument(
                "--learning-rate",
                type=float,
                metavar="LR",
                help="Override learning rate",
            )

        if not _parser_has_arg(parser, "--eval-every"):
            parser.add_argument(
                "--eval-every",
                type=int,
                metavar="N",
                help="Override evaluation frequency (steps)",
            )

    # Chain control arguments
    if not _parser_has_arg(parser, "--epochs"):
        parser.add_argument(
            "--epochs",
            type=int,
            metavar="N",
            help="Override config epochs (number of times to repeat config)",
        )

    if not _parser_has_arg(parser, "--next-config"):
        parser.add_argument(
            "--next-config",
            type=str,
            metavar="CONFIG",
            help="Override next config to load after completion",
        )

    if not _parser_has_arg(parser, "--no-chain"):
        parser.add_argument(
            "--no-chain",
            action="store_true",
            help="Disable config chaining (run once and stop, ignore epochs/next_config)",
        )

    return parser


def build_cli_overrides(args: argparse.Namespace) -> Dict[str, Any]:
    """
    Build override dictionary from argparse namespace.

    Extracts override values from parsed arguments and returns
    them in a format suitable for merge_cli_overrides().

    Args:
        args: Parsed argparse namespace

    Returns:
        Dictionary of override values (only includes non-None values)

    Example:
        >>> parser = argparse.ArgumentParser()
        >>> add_run_arguments(parser)
        >>> args = parser.parse_args(["--run", "stage2_debug", "--batch-size", "64"])
        >>> build_cli_overrides(args)
        {"batch_size": 64}
    """
    overrides = {}

    # Training parameter overrides
    if hasattr(args, "batch_size") and args.batch_size is not None:
        overrides["batch_size"] = args.batch_size

    if hasattr(args, "learning_rate") and args.learning_rate is not None:
        overrides["learning_rate"] = args.learning_rate

    if hasattr(args, "eval_every") and args.eval_every is not None:
        overrides["eval_every"] = args.eval_every

    # Stage slicing (stored for later use, not merged into config_data)
    if hasattr(args, "start_stage") and args.start_stage is not None:
        overrides["start_stage"] = args.start_stage

    if hasattr(args, "end_stage") and args.end_stage is not None:
        overrides["end_stage"] = args.end_stage

    # Chain control overrides
    if hasattr(args, "epochs") and args.epochs is not None:
        overrides["epochs"] = args.epochs

    if hasattr(args, "next_config") and args.next_config is not None:
        overrides["next_config"] = args.next_config

    if hasattr(args, "no_chain") and args.no_chain:
        overrides["no_chain"] = True

    return overrides
