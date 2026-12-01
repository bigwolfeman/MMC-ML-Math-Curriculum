#!/usr/bin/env python3
"""Run the fail-closed certification coverage gate for the Hydra schedule."""
from __future__ import annotations

import argparse
from pathlib import Path

from hydra import compose, initialize_config_dir
from omegaconf import OmegaConf

from olympiad_data.certification.coverage import audit_certification_coverage
from olympiad_data.curriculum.schedule_compose import (
    compose_schedule_fragments,
    real_sample_stages,
)


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--config-name", default="train/morph_seed_512_math_v2")
    parser.add_argument("--config-dir", type=Path, default=Path("configs"))
    parser.add_argument("--seeds-per-type", type=int, default=1)
    args = parser.parse_args()
    config_dir = args.config_dir.resolve()
    with initialize_config_dir(config_dir=str(config_dir), version_base=None):
        config = compose(config_name=args.config_name)
    schedule = compose_schedule_fragments(
        OmegaConf.to_container(config.curriculum.schedule_fragments, resolve=True),
        config_root=config_dir,
        stage1_id=str(config.curriculum.stage1.stage_id),
    )
    report = audit_certification_coverage(
        real_sample_stages(schedule),
        policy=str(config.curriculum.certification.policy),
        seeds_per_problem_type=args.seeds_per_type,
    )
    print(
        f"certification coverage: accepted={report.accepted}/{report.attempted} "
        f"rejected={report.rejected}"
    )
    for stage, count in report.failures_by_stage().items():
        print(f"  {stage}: {count} rejected")
    report.raise_for_incomplete()


if __name__ == "__main__":
    main()
