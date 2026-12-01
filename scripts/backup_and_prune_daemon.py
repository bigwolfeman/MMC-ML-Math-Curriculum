#!/usr/bin/env python3
"""Continuous checkpoint rsync backup to remote storage with local pruning.

Periodically syncs all checkpoint (*.pt) files to a remote server using rsync
over SSH. Once a checkpoint is confirmed on the remote server, older local
checkpoints beyond --keep-recent are pruned to stay within local disk limits.
"""

from __future__ import annotations

import argparse
import os
import re
import subprocess
import sys
import time
from pathlib import Path


CHECKPOINT_PATTERN = re.compile(
    r"^(?:step_\d+|final_step_\d+|completed_stage_.+|stage1_tokens_.+)\.pt$"
)


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Continuous checkpoint backup & pruning daemon"
    )
    parser.add_argument(
        "--checkpoint-dir",
        type=Path,
        default=Path("checkpoints/morph_seed_d512_repair_rerun_v2"),
        help="Local directory containing checkpoints to back up",
    )
    parser.add_argument(
        "--remote-host",
        type=str,
        default=os.environ.get("BACKUP_HOST"),
        required="BACKUP_HOST" not in os.environ,
        help="Remote server IP / hostname (or env BACKUP_HOST)",
    )
    parser.add_argument(
        "--remote-user",
        type=str,
        default=os.environ.get("BACKUP_USER"),
        required="BACKUP_USER" not in os.environ,
        help="Remote SSH user (or env BACKUP_USER)",
    )
    parser.add_argument(
        "--remote-dir",
        type=str,
        default=os.environ.get("BACKUP_DIR"),
        required="BACKUP_DIR" not in os.environ,
        help="Remote directory destination path (or env BACKUP_DIR)",
    )
    parser.add_argument(
        "--ssh-key",
        type=str,
        default=os.environ.get("SSH_KEY"),
        required="SSH_KEY" not in os.environ,
        help="Path to SSH private key for remote server authentication (or env SSH_KEY)",
    )
    parser.add_argument(
        "--ssh-port",
        type=int,
        default=22,
        help="Remote SSH port",
    )
    parser.add_argument(
        "--keep-recent",
        type=int,
        default=2,
        help="Number of most recent checkpoints to keep locally",
    )
    parser.add_argument(
        "--interval",
        type=int,
        default=120,
        help="Check interval in seconds",
    )
    parser.add_argument(
        "--dry-run",
        action="store_true",
        help="Log actions without modifying files or syncing",
    )
    return parser.parse_args()


def run_cmd(cmd: list[str], *, check: bool = True) -> subprocess.CompletedProcess[str]:
    return subprocess.run(
        cmd,
        capture_output=True,
        text=True,
        check=check,
    )


def sync_and_prune(args: argparse.Namespace) -> None:
    if not args.checkpoint_dir.is_dir():
        return

    # Build SSH command options
    ssh_opts = f"ssh -i {args.ssh_key} -p {args.ssh_port} -o StrictHostKeyChecking=accept-new -o ConnectTimeout=15"

    # Ensure remote directory exists
    mkdir_cmd = [
        "ssh",
        "-i",
        args.ssh_key,
        "-p",
        str(args.ssh_port),
        "-o",
        "StrictHostKeyChecking=accept-new",
        "-o",
        "ConnectTimeout=15",
        f"{args.remote_user}@{args.remote_host}",
        f"mkdir -p {args.remote_dir}",
    ]
    try:
        run_cmd(mkdir_cmd, check=True)
    except subprocess.CalledProcessError as err:
        print(f"[!] Failed to reach remote host or create remote dir: {err.stderr.strip()}", file=sys.stderr)
        return

    # 1. Rsync all .pt files to remote destination
    rsync_cmd = [
        "rsync",
        "-avz",
        "--timeout=300",
        "--include=*.pt",
        "--exclude=*",
        "-e",
        ssh_opts,
        f"{args.checkpoint_dir}/",
        f"{args.remote_user}@{args.remote_host}:{args.remote_dir}",
    ]

    if args.dry_run:
        print(f"[*] [DRY RUN] Would run: {' '.join(rsync_cmd)}")
    else:
        try:
            rsync_res = run_cmd(rsync_cmd, check=True)
            if rsync_res.stdout.strip():
                print(f"[*] Rsync synced changes:\n{rsync_res.stdout.strip()}")
        except subprocess.CalledProcessError as err:
            print(f"[!] Rsync backup failed: {err.stderr.strip()}", file=sys.stderr)
            return

    # 2. Identify local checkpoints eligible for pruning
    pt_files = [
        p
        for p in args.checkpoint_dir.iterdir()
        if p.is_file() and CHECKPOINT_PATTERN.match(p.name)
    ]
    if len(pt_files) <= args.keep_recent:
        return

    # Sort by modification time (oldest first)
    pt_files.sort(key=lambda p: p.stat().st_mtime)
    to_prune = pt_files[: -args.keep_recent]

    # 3. Check remote directory contents to confirm files exist remotely before local deletion
    list_cmd = [
        "ssh",
        "-i",
        args.ssh_key,
        "-p",
        str(args.ssh_port),
        "-o",
        "StrictHostKeyChecking=accept-new",
        "-o",
        "ConnectTimeout=15",
        f"{args.remote_user}@{args.remote_host}",
        f"ls -1 {args.remote_dir}",
    ]
    try:
        list_res = run_cmd(list_cmd, check=True)
        remote_files = set(list_res.stdout.splitlines())
    except subprocess.CalledProcessError as err:
        print(f"[!] Failed to list remote files for prune verification: {err.stderr.strip()}", file=sys.stderr)
        return

    for file_path in to_prune:
        if file_path.name in remote_files:
            if args.dry_run:
                print(f"[*] [DRY RUN] Would prune verified local checkpoint: {file_path.name}")
            else:
                try:
                    file_path.unlink()
                    print(f"[*] Pruned backed-up local checkpoint: {file_path.name}")
                except OSError as err:
                    print(f"[!] Failed to delete {file_path.name}: {err}", file=sys.stderr)
        else:
            print(f"[!] Skipping prune for {file_path.name}: not confirmed on remote server", file=sys.stderr)


def main() -> None:
    args = parse_args()
    print("[*] Checkpoint backup daemon active:")
    print(f"    Source: {args.checkpoint_dir}")
    print(f"    Remote: {args.remote_user}@{args.remote_host}:{args.remote_dir}")
    print(f"    Keep Local Recent: {args.keep_recent}")
    print(f"    Check Interval: {args.interval}s")

    while True:
        try:
            sync_and_prune(args)
        except (subprocess.SubprocessError, OSError, ValueError) as exc:
            print(f"[!] Expected error in sync cycle: {exc}", file=sys.stderr)
        except Exception as exc:
            print(f"[!] Unexpected error in sync cycle: {exc}", file=sys.stderr)
            raise
        time.sleep(args.interval)


if __name__ == "__main__":
    main()
