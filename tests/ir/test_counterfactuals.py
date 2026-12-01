import json

from mmc.ir.counterfactuals import generate_value_counterfactuals
from mmc.ir.serialize import record_from_dict
from mmc.ir.validators import certify_ir


def test_gsm8k_value_counterfactuals_remain_grounded_and_executable():
    from mmc.core.local_data import require_local_file

    source = require_local_file("data/ir/gsm8k_v2/gsm8k_ir.train.jsonl", "build it with scripts/convert_gsm8k_to_ir.py")
    with open(source, encoding="utf-8") as handle:
        records = [record_from_dict(json.loads(next(handle))) for _ in range(64)]

    candidates = [
        candidate
        for record in records
        for candidate in generate_value_counterfactuals(record, variants=3)
    ]

    assert len(candidates) >= 180
    reports = [certify_ir(candidate) for candidate in candidates]
    accepted = [report for report in reports if report.accepted]

    assert len(accepted) / len(reports) >= 0.95
    assert all(not report.failed_checks() for report in accepted)
