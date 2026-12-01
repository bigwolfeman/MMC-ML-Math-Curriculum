#!/usr/bin/env python3
"""Hydra-configured, fail-closed composition of certified IR JSONL artifacts."""
from __future__ import annotations

import hashlib
import json
from pathlib import Path

import hydra
from omegaconf import DictConfig, OmegaConf

from olympiad_data.ir.serialize import record_from_dict, record_to_dict
from olympiad_data.ir.validators import certify_ir


ROOT = Path(__file__).resolve().parents[1]


@hydra.main(
    version_base="1.3",
    config_path="../configs/data_build",
    config_name="stage1_paraphrase_pairs",
)
def main(config: DictConfig) -> None:
    output = ROOT / str(config.output_jsonl)
    manifest_path = ROOT / str(config.manifest)
    output.parent.mkdir(parents=True, exist_ok=True)
    digest = hashlib.sha256()
    count = 0
    seen = set()
    per_input = {}
    with output.open("w", encoding="utf-8") as writer:
        for raw_path in config.inputs:
            path = ROOT / str(raw_path)
            accepted = 0
            with path.open(encoding="utf-8") as reader:
                for line in reader:
                    if not line.strip():
                        continue
                    record = record_from_dict(json.loads(line))
                    if record.problem_id in seen:
                        raise ValueError(f"duplicate problem_id: {record.problem_id}")
                    report = certify_ir(record)
                    if not report.accepted:
                        raise RuntimeError(
                            f"input {path} contains rejected record {record.problem_id}: "
                            + ", ".join(check.id for check in report.failed_checks())
                        )
                    encoded = json.dumps(
                        record_to_dict(record), sort_keys=True, separators=(",", ":")
                    ) + "\n"
                    writer.write(encoded)
                    digest.update(encoded.encode())
                    seen.add(record.problem_id)
                    accepted += 1
                    count += 1
            per_input[str(raw_path)] = accepted
    manifest = {
        "resolved_config": OmegaConf.to_container(config, resolve=True),
        "records": count,
        "records_by_input": per_input,
        "output_sha256": digest.hexdigest(),
    }
    manifest_path.write_text(json.dumps(manifest, indent=2, sort_keys=True), encoding="utf-8")
    print(json.dumps(manifest, indent=2, sort_keys=True))


if __name__ == "__main__":
    main()
