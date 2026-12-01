"""The 71-84 sibling answer binders do not depend on module import order.

`_answer_bind` imports the cluster binder modules and then
`_answer_bind_siblings` at its bottom. A sibling binds through its parent's
binder. That lookup once ran at import time, so a process that imported a
cluster module first (test_hypothesis_ledger_tables imports `_answer_bind_c81_84`)
left every sibling of that cluster unbound: `expected_answer` returned None and
a wrong answer certified. Each case runs in a fresh interpreter, because inside
this process the modules are already imported and the order is fixed.
"""
from __future__ import annotations

import json
import os
import subprocess
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[2]
ORACLES = "olympiad_data.certification.oracles"

_PROBE = """
import base64, importlib, json, random, sys
importlib.import_module(sys.argv[1])
import olympiad_data.generators  # noqa: F401
from olympiad_data.certification.oracles._answer_bind import expected_answer
from olympiad_data.generators.registry import GeneratorRegistry
from olympiad_data.generators.verified_goal_siblings import SIBLINGS
out = {}
for stage in sorted(SIBLINGS):
    name = GeneratorRegistry.for_stage(stage, instantiate=False)[0]
    problem = GeneratorRegistry.get(name).generate(difficulty=1.0, _rng=random.Random(1))
    checks = json.loads(base64.urlsafe_b64decode(problem.cert_payload[4:]))["checks"]
    out[stage] = [expected_answer(stage, checks), problem.answer]
print(json.dumps(out))
"""


def _bound_answers(first_module: str) -> dict[str, list]:
    result = subprocess.run(
        [sys.executable, "-c", _PROBE, first_module],
        cwd=ROOT,
        env={**os.environ, "PYTHONPATH": str(ROOT / "src"), "OMP_NUM_THREADS": "1"},
        capture_output=True,
        text=True,
        check=True,
    )
    return json.loads(result.stdout.strip().splitlines()[-1])


@pytest.fixture(scope="module")
def reference():
    answers = _bound_answers(f"{ORACLES}._answer_bind")
    bound = {stage for stage, (bound, answer) in answers.items() if bound is not None}
    # Non-vacuous: the reference order binds most siblings, and every bound
    # answer is the generator's answer.
    assert len(bound) >= 100, len(bound)
    assert all(answers[stage][0] == answers[stage][1] for stage in bound)
    return answers


@pytest.mark.parametrize(
    "first",
    ["_answer_bind_c73", "_answer_bind_c74_76", "_answer_bind_c77_80",
     "_answer_bind_c81_84", "_answer_bind_siblings"],
)
def test_sibling_binding_is_the_same_whatever_module_is_imported_first(reference, first):
    answers = _bound_answers(f"{ORACLES}.{first}")
    changed = sorted(stage for stage in reference if answers[stage] != reference[stage])
    assert not changed, (first, changed)
