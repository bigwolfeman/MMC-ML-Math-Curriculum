#!/usr/bin/env python3
"""Hash and seal every artifact in the configured Stage 1 shard inventory."""
from __future__ import annotations

import hashlib
import json
from pathlib import Path

import hydra
from omegaconf import DictConfig, OmegaConf


ROOT = Path(__file__).resolve().parents[1]
ARTIFACTS = ("tokens.u16.bin", "doc_offsets.i64.npy", "doc_lens.i32.npy")


def _sha256(path: Path, chunk_bytes: int) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        while chunk := handle.read(chunk_bytes):
            digest.update(chunk)
    return digest.hexdigest()


@hydra.main(
    version_base="1.3",
    config_path="../configs/data_build",
    config_name="seal_stage1_shards",
)
def main(config: DictConfig) -> None:
    report = {}
    for raw_dir in config.shards:
        directory = ROOT / str(raw_dir)
        meta_path = directory / "meta.json"
        if not meta_path.is_file():
            raise FileNotFoundError(meta_path)
        hashes = {}
        for name in ARTIFACTS:
            path = directory / name
            if not path.is_file():
                raise FileNotFoundError(path)
            hashes[name] = _sha256(path, int(config.chunk_bytes))
        meta = json.loads(meta_path.read_text(encoding="utf-8"))
        meta["artifact_sha256"] = hashes
        meta["seal_config"] = OmegaConf.to_container(config, resolve=True)
        meta_path.write_text(json.dumps(meta, indent=2, sort_keys=True), encoding="utf-8")
        token_path = directory / "tokens.u16.bin"
        stat = token_path.stat()
        (directory / "tokens.sha256").write_text(
            f"{stat.st_size}:{stat.st_mtime_ns} {hashes['tokens.u16.bin']}\n",
            encoding="utf-8",
        )
        report[str(raw_dir)] = hashes
        print(f"[*] sealed {raw_dir}: {hashes['tokens.u16.bin']}")
    print(json.dumps(report, indent=2, sort_keys=True))


if __name__ == "__main__":
    main()
