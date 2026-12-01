#!/usr/bin/env python3
"""Migrate a pre-cleanup training checkpoint to the teacher-forcing trainer.

Spec 01 renamed the trainer module and dropped its adversarial machinery. A
checkpoint written before that rename pickles the old config class by name, so
``torch.load(..., weights_only=True)`` refuses it and the new loader cannot read
it at all. This script rewrites the checkpoint once:

  * the pickled trainer config is remapped to ``TeacherForcingConfig``, keeping
    only the fields that class still declares;
  * the second network's weights and optimizer state are dropped, along with its
    accuracy EMA;
  * everything else, including every generator tensor and the optimizer state,
    is copied through byte-for-byte.

This file is the ONLY place the old module path appears as a literal. That is
deliberate: the trainer's loader detects an old checkpoint by catching the
unpickling failure and naming this script, so the rest of the tree stays clean
(spec 01 section 2.3).

MEASURED 2026-09-14: every checkpoint this project has written needs this, not
just the Track A baseline the spec named. All five checkpoints referenced by a
live config or test fail ``weights_only=True`` on the retired class. That is why
``--in-place`` exists: a config that names a checkpoint by path keeps working,
and a 442 GB checkpoint tree is not duplicated to migrate five files. In-place
still writes a temp file and renames, and it re-reads the result and compares
every kept tensor against the source before replacing anything.

Usage:
    ./.venv/bin/python scripts/migrate_checkpoint_trainer_config.py <checkpoint.pt>   # -> <checkpoint>.migrated.pt
    ./.venv/bin/python scripts/migrate_checkpoint_trainer_config.py <in.pt> -o <out.pt>
    ./.venv/bin/python scripts/migrate_checkpoint_trainer_config.py --in-place <a.pt> <b.pt> ...
"""
from __future__ import annotations

import argparse
import dataclasses
import hashlib
import os
import pickle
import sys
from pathlib import Path
from typing import Any, Dict

import torch

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "src"))

from olympiad_data.training.teacher_forcing import TeacherForcingConfig  # noqa: E402

OLD_MODULE = "olympiad_data.training.professor_forcing"
OLD_CLASS = "ProfessorForcingConfig"

# Keys written by the old trainer for the second network. Dropped wholesale.
DROPPED_KEYS = (
    "discriminator_state_dict",
    "disc_optimizer_state_dict",
    "disc_accuracy_ema",
)


class _RemappingUnpickler(pickle.Unpickler):
    """Map the retired trainer config class onto the surviving one."""

    def find_class(self, module: str, name: str):
        if module == OLD_MODULE and name == OLD_CLASS:
            return TeacherForcingConfig
        return super().find_class(module, name)


def _load(path: Path) -> Any:
    return torch.load(
        path,
        map_location="cpu",
        weights_only=False,
        pickle_module=_PickleModule,
    )


class _PickleModule:
    """A ``pickle`` stand-in whose ``Unpickler`` is the remapping one."""

    Unpickler = _RemappingUnpickler
    load = staticmethod(pickle.load)
    dump = staticmethod(pickle.dump)
    Pickler = pickle.Pickler
    HIGHEST_PROTOCOL = pickle.HIGHEST_PROTOCOL
    DEFAULT_PROTOCOL = pickle.DEFAULT_PROTOCOL


def _tensor_count(value: Any) -> int:
    if isinstance(value, dict):
        return sum(1 for v in value.values() if torch.is_tensor(v))
    return 0


def _rebuild_config(raw: Any) -> tuple[Any, list[str], list[str]]:
    """Re-instantiate the trainer config, reporting which fields moved.

    ``find_class`` hands the old ``__dict__`` straight to the new class, so a
    remapped object can carry fields the new dataclass no longer declares. Build
    a clean instance from the fields that survived.
    """
    if not isinstance(raw, TeacherForcingConfig):
        return raw, [], []
    declared = {f.name for f in dataclasses.fields(TeacherForcingConfig)}
    present = dict(vars(raw))
    kept = sorted(k for k in present if k in declared)
    dropped = sorted(k for k in present if k not in declared)
    return TeacherForcingConfig(**{k: present[k] for k in kept}), kept, dropped


def _verify(src_checkpoint: Dict[str, Any], written: Path) -> int:
    """Re-read the written file and compare every kept tensor against the source."""
    torch.serialization.add_safe_globals([TeacherForcingConfig])
    back = torch.load(written, map_location="cpu", weights_only=True)
    compared = 0
    for key, value in src_checkpoint.items():
        if key in DROPPED_KEYS:
            continue
        if key not in back:
            raise SystemExit(f"verify failed: {written} lost key {key!r}")
        if isinstance(value, dict):
            for name, tensor in value.items():
                if not torch.is_tensor(tensor):
                    continue
                if not torch.equal(tensor, back[key][name]):
                    raise SystemExit(f"verify failed: {written} tensor {key}.{name} differs")
                compared += 1
    return compared


def migrate(src: Path, dst: Path, *, in_place: bool = False) -> Dict[str, Any]:
    checkpoint = _load(src)
    if not isinstance(checkpoint, dict):
        raise SystemExit(f"{src}: expected a dict checkpoint, got {type(checkpoint)!r}")

    report: Dict[str, Any] = {"dropped_tensors": {}, "kept_fields": [], "dropped_fields": []}

    for key in DROPPED_KEYS:
        if key in checkpoint:
            report["dropped_tensors"][key] = _tensor_count(checkpoint[key])
            del checkpoint[key]

    if "config" in checkpoint:
        rebuilt, kept, dropped = _rebuild_config(checkpoint["config"])
        checkpoint["config"] = rebuilt
        report["kept_fields"] = kept
        report["dropped_fields"] = dropped

    tmp = dst.with_suffix(dst.suffix + ".tmp")
    torch.save(checkpoint, tmp)
    report["verified_tensors"] = _verify(checkpoint, tmp)
    os.replace(tmp, dst)
    report["in_place"] = in_place
    report["global_step"] = checkpoint.get("global_step")
    report["generator_tensors"] = _tensor_count(checkpoint.get("generator_state_dict", {}))
    return report


def _sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with open(path, "rb") as handle:
        for chunk in iter(lambda: handle.read(1 << 20), b""):
            digest.update(chunk)
    return digest.hexdigest()


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("checkpoint", type=Path, nargs="+")
    parser.add_argument(
        "-o", "--output", type=Path, default=None,
        help="output path for a single checkpoint (default: <name>.migrated.pt)",
    )
    parser.add_argument(
        "--in-place", action="store_true",
        help="replace each checkpoint with its migrated form, after verifying "
             "every kept tensor survived",
    )
    args = parser.parse_args()

    if args.in_place and args.output is not None:
        raise SystemExit("--in-place and --output are mutually exclusive")
    if args.output is not None and len(args.checkpoint) != 1:
        raise SystemExit("--output takes exactly one checkpoint")

    for src in args.checkpoint:
        if not src.exists():
            raise SystemExit(f"no such checkpoint: {src}")
        if args.in_place:
            dst = src
        else:
            dst = args.output or src.with_suffix(".migrated.pt")
            if dst.exists():
                raise SystemExit(f"refusing to overwrite an existing file: {dst}")

        before = _sha256(src)
        report = migrate(src, dst, in_place=args.in_place)

        print(f"[*] {src}" + ("  (in place)" if args.in_place else f" -> {dst}"))
        print(f"    global_step:        {report['global_step']}")
        print(f"    generator tensors:  {report['generator_tensors']}")
        print(f"    verified tensors:   {report['verified_tensors']} re-read and compared")
        if report["dropped_tensors"]:
            for key, count in report["dropped_tensors"].items():
                print(f"    dropped {key}: {count} tensors")
        else:
            print("    dropped: nothing (checkpoint carried no second-network state)")
        print(f"    config fields kept:    {', '.join(report['kept_fields']) or '(none)'}")
        print(f"    config fields dropped: {', '.join(report['dropped_fields']) or '(none)'}")
        print(f"    sha256 before: {before}")
        print(f"    sha256 after:  {_sha256(dst)}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
