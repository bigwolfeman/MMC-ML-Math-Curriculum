#!/usr/bin/env python3
"""
CLI tool for migrating curriculum checkpoint files from legacy stage IDs to decimal format.

This tool migrates checkpoint files from old letter-based substage IDs (e.g., "2a", "2b")
to the new decimal-based format (e.g., "2.1", "2.2").

Usage:
    # Preview migration (dry run)
    python -m olympiad_data.runs.migration --input checkpoint.json --dry-run

    # Migrate to new file
    python -m olympiad_data.runs.migration --input checkpoint.json --output new_checkpoint.json

    # Migrate in-place
    python -m olympiad_data.runs.migration --input checkpoint.json --in-place

    # Migrate all checkpoints in a directory
    python -m olympiad_data.runs.migration --directory checkpoints/ --in-place
"""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path
from typing import Optional

from olympiad_data.curriculum.checkpoint import (
    migrate_checkpoint_stage_ids,
    get_checkpoint_info,
)


def migrate_single_checkpoint(
    input_path: Path,
    output_path: Optional[Path] = None,
    in_place: bool = False,
    dry_run: bool = False,
    verbose: bool = False,
) -> bool:
    """
    Migrate a single checkpoint file.

    Args:
        input_path: Path to checkpoint to migrate
        output_path: Path to save migrated checkpoint (if not in_place)
        in_place: If True, overwrite input file
        dry_run: If True, preview changes without saving
        verbose: If True, print detailed migration report

    Returns:
        True if migration was successful or would succeed, False otherwise
    """
    if verbose:
        print(f"Processing: {input_path}")

    # Check if file exists
    if not input_path.exists():
        print(f"Error: File not found: {input_path}", file=sys.stderr)
        return False

    # Get checkpoint info before migration
    info = get_checkpoint_info(input_path)
    if info is None:
        print(f"Error: Invalid checkpoint file: {input_path}", file=sys.stderr)
        return False

    try:
        # Perform migration
        report = migrate_checkpoint_stage_ids(
            input_path=input_path,
            output_path=output_path,
            in_place=in_place,
            dry_run=dry_run,
        )

        # Print report
        if report["migrated_count"] == 0:
            if verbose:
                print(f"  No changes needed - checkpoint already uses decimal IDs")
        else:
            if dry_run:
                print(f"  Would migrate {report['migrated_count']} stage IDs:")
            else:
                print(f"  Migrated {report['migrated_count']} stage IDs:")

            # Show changes
            if verbose and report["changes"]:
                for old_id, new_id in sorted(report["changes"].items()):
                    print(f"    {old_id} -> {new_id}")

            # Show current_stage change
            if report["current_stage_migrated"] and verbose:
                old, new = report["current_stage_change"]
                print(f"  Current stage: {old} -> {new}")

        # Show output location
        if not dry_run:
            if in_place:
                print(f"  Updated: {input_path}")
            elif output_path:
                print(f"  Saved to: {output_path}")

        return True

    except Exception as e:
        print(f"Error migrating {input_path}: {e}", file=sys.stderr)
        return False


def migrate_directory(
    directory: Path,
    in_place: bool = False,
    dry_run: bool = False,
    verbose: bool = False,
    output_dir: Optional[Path] = None,
) -> tuple[int, int]:
    """
    Migrate all checkpoint files in a directory.

    Args:
        directory: Directory containing checkpoints
        in_place: If True, overwrite input files
        dry_run: If True, preview changes without saving
        verbose: If True, print detailed reports
        output_dir: Directory to save migrated checkpoints (if not in_place)

    Returns:
        Tuple of (successful_count, failed_count)
    """
    # Find all JSON files
    checkpoint_files = list(directory.glob("*.json"))

    if not checkpoint_files:
        print(f"No checkpoint files found in {directory}")
        return 0, 0

    print(f"Found {len(checkpoint_files)} checkpoint file(s)")
    print()

    successful = 0
    failed = 0

    for checkpoint_path in sorted(checkpoint_files):
        # Determine output path
        if output_dir and not in_place:
            output_path = output_dir / checkpoint_path.name
        else:
            output_path = None

        # Migrate
        success = migrate_single_checkpoint(
            input_path=checkpoint_path,
            output_path=output_path,
            in_place=in_place,
            dry_run=dry_run,
            verbose=verbose,
        )

        if success:
            successful += 1
        else:
            failed += 1

        if verbose:
            print()

    return successful, failed


def main() -> int:
    """Main CLI entry point."""
    parser = argparse.ArgumentParser(
        description="Migrate curriculum checkpoint files from legacy to decimal stage IDs",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  # Preview migration
  %(prog)s --input checkpoint.json --dry-run

  # Migrate to new file
  %(prog)s --input checkpoint.json --output new_checkpoint.json

  # Migrate in-place
  %(prog)s --input checkpoint.json --in-place

  # Migrate all checkpoints in directory
  %(prog)s --directory checkpoints/ --in-place
        """,
    )

    # Input options
    input_group = parser.add_mutually_exclusive_group(required=True)
    input_group.add_argument(
        "--input",
        "-i",
        type=Path,
        help="Path to checkpoint file to migrate",
    )
    input_group.add_argument(
        "--directory",
        "-d",
        type=Path,
        help="Directory containing checkpoint files to migrate",
    )

    # Output options
    parser.add_argument(
        "--output",
        "-o",
        type=Path,
        help="Path to save migrated checkpoint (for single file mode)",
    )
    parser.add_argument(
        "--output-dir",
        type=Path,
        help="Directory to save migrated checkpoints (for directory mode)",
    )
    parser.add_argument(
        "--in-place",
        action="store_true",
        help="Overwrite input file(s) with migrated version",
    )

    # Operation options
    parser.add_argument(
        "--dry-run",
        action="store_true",
        help="Preview changes without saving",
    )
    parser.add_argument(
        "--verbose",
        "-v",
        action="store_true",
        help="Print detailed migration reports",
    )

    args = parser.parse_args()

    # Validate arguments
    if args.input and args.output_dir:
        parser.error("--output-dir can only be used with --directory")

    if args.input and not args.in_place and not args.output and not args.dry_run:
        parser.error("Must specify --output, --in-place, or --dry-run")

    if args.directory and not args.in_place and not args.output_dir and not args.dry_run:
        parser.error("Must specify --output-dir, --in-place, or --dry-run")

    # Create output directory if needed
    if args.output_dir:
        args.output_dir.mkdir(parents=True, exist_ok=True)

    # Execute migration
    if args.input:
        # Single file mode
        success = migrate_single_checkpoint(
            input_path=args.input,
            output_path=args.output,
            in_place=args.in_place,
            dry_run=args.dry_run,
            verbose=args.verbose,
        )
        return 0 if success else 1

    else:
        # Directory mode
        if not args.directory.exists():
            print(f"Error: Directory not found: {args.directory}", file=sys.stderr)
            return 1

        if not args.directory.is_dir():
            print(f"Error: Not a directory: {args.directory}", file=sys.stderr)
            return 1

        successful, failed = migrate_directory(
            directory=args.directory,
            in_place=args.in_place,
            dry_run=args.dry_run,
            verbose=args.verbose,
            output_dir=args.output_dir,
        )

        print()
        print(f"Summary: {successful} successful, {failed} failed")

        return 0 if failed == 0 else 1


if __name__ == "__main__":
    sys.exit(main())
