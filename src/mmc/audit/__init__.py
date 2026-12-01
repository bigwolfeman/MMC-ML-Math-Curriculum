"""Read-only generator-repetition audit.

Public surface:

* :mod:`mmc.audit.detectors` — pure repetition/leakage detectors.
* :mod:`mmc.audit.generator_repetition` — enumeration, deterministic
  sampling, and the work-unit runner.
* :mod:`mmc.audit.reporting` — summary rollups and Markdown rendering.
"""

from mmc.audit.detectors import Finding, Sample
from mmc.audit.generator_repetition import (
    AuditConfig,
    ContractRule,
    ExclusionReport,
    WorkUnit,
    build_work_units,
    compose_production_surface,
    generate_sample,
    run_audit,
    run_work_unit,
)

__all__ = [
    "AuditConfig",
    "ContractRule",
    "ExclusionReport",
    "Finding",
    "Sample",
    "WorkUnit",
    "build_work_units",
    "compose_production_surface",
    "generate_sample",
    "run_audit",
    "run_work_unit",
]
