"""Make `pytest tests/` work from a fresh checkout: the package lives in src/
(no install step required)."""
from __future__ import annotations

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SRC = ROOT / "src"
if str(SRC) not in sys.path:
    sys.path.insert(0, str(SRC))
# Several tests import an audit harness from `scripts/` (e.g.
# test_shortcut_38_47 -> scripts.audit_cheap_solver). `scripts` is a namespace
# package, so it resolves only with the repo ROOT on sys.path -- without this
# the import raises at COLLECTION time, which aborts the entire run rather than
# failing one file.
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))


import pytest  # noqa: E402


@pytest.hookimpl(hookwrapper=True)
def pytest_runtest_makereport(item, call):
    """A test that needs locally built data (band 85 IR pool, ReAct sources) is skipped, not failed, on a
    clone without that data. The reason names the file and how to build it (mmc.core.local_data)."""
    outcome = yield
    report = outcome.get_result()
    if call.excinfo is None or report.skipped:
        return
    from mmc.core.local_data import LocalDataMissing

    if call.excinfo.errisinstance(LocalDataMissing):
        report.outcome = "skipped"
        report.longrepr = (str(item.path), item.location[1] or 0, f"Skipped: {call.excinfo.value}")
