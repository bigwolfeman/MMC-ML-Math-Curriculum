#!/usr/bin/env python3
"""Build and certify deterministic GSM8K value counterfactual IR records."""
from __future__ import annotations

import hashlib
import json
from collections import Counter
from pathlib import Path

import hydra
from omegaconf import DictConfig, OmegaConf

from olympiad_data.ir.counterfactuals import generate_value_counterfactuals
from olympiad_data.ir.serialize import record_from_dict, record_to_dict
from olympiad_data.ir.validators import certify_ir


ROOT = Path(__file__).resolve().parents[1]


@hydra.main(
    version_base="1.3",
    config_path="../configs/data_build",
    config_name="stage1_counterfactuals",
)
def main(config: DictConfig) -> None:
    source = ROOT / str(config.input_jsonl)
    output = ROOT / str(config.output_jsonl)
    manifest_path = ROOT / str(config.manifest)
    if not source.is_file():
        raise FileNotFoundError(source)
    output.parent.mkdir(parents=True, exist_ok=True)

    accepted = 0
    candidates = 0
    source_records = 0
    rejected = Counter()
    generation_errors = Counter()
    digest = hashlib.sha256()
    with source.open(encoding="utf-8") as reader, output.open(
        "w", encoding="utf-8"
    ) as writer:
        for line in reader:
            source_records += 1
            record = record_from_dict(json.loads(line))
            candidates += int(config.variants_per_record)
            try:
                generated = generate_value_counterfactuals(
                    record, variants=int(config.variants_per_record)
                )
            except ValueError as exc:
                generation_errors[str(exc)] += 1
                continue
            for candidate in generated:
                report = certify_ir(candidate)
                if not report.accepted:
                    for check in report.failed_checks():
                        rejected[check.id] += 1
                    continue
                encoded = json.dumps(
                    record_to_dict(candidate), sort_keys=True, separators=(",", ":")
                )
                writer.write(encoded + "\n")
                digest.update((encoded + "\n").encode())
                accepted += 1

    compiler_output = ROOT / str(config.compiler_output_jsonl)
    compiler_digest = hashlib.sha256()
    compiler_records = 0
    with compiler_output.open("w", encoding="utf-8") as writer:
        for path in (source, output):
            with path.open(encoding="utf-8") as reader:
                for line in reader:
                    if not line.strip():
                        continue
                    record = record_from_dict(json.loads(line))
                    report = certify_ir(record)
                    if not report.accepted:
                        raise RuntimeError(
                            f"compiler union contains rejected record {record.problem_id}"
                        )
                    encoded_line = line if line.endswith("\n") else line + "\n"
                    writer.write(encoded_line)
                    compiler_digest.update(encoded_line.encode())
                    compiler_records += 1

    manifest = {
        "resolved_config": OmegaConf.to_container(config, resolve=True),
        "source_records": source_records,
        "candidate_records": candidates,
        "accepted_records": accepted,
        "acceptance_rate": accepted / candidates if candidates else 0.0,
        "rejected_checks": dict(sorted(rejected.items())),
        "generation_errors": dict(sorted(generation_errors.items())),
        "output_sha256": digest.hexdigest(),
        "compiler_records": compiler_records,
        "compiler_output_sha256": compiler_digest.hexdigest(),
    }
    manifest_path.write_text(
        json.dumps(manifest, indent=2, sort_keys=True), encoding="utf-8"
    )
    if bool(config.certification_required) and (
        not candidates or accepted / candidates < float(config.min_acceptance_rate)
    ):
        raise RuntimeError(
            f"counterfactual acceptance rate {accepted}/{candidates} is below "
            f"{float(config.min_acceptance_rate):.1%}; rejects={dict(rejected)}"
        )
    print(json.dumps(manifest, indent=2, sort_keys=True))


if __name__ == "__main__":
    main()
