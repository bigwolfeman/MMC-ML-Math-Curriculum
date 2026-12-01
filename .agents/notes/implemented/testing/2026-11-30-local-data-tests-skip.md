# Agent Note: tests that need locally built data skip on a clean clone

Status: implemented

Date: 2026-11-30. Owner: the maintainer. Author: Claude (public-release prep).

## Problem

Band 85 (`generators/ir_bridge.py`) and the ReAct bridges (`generators/react_bridge.py`) read files built locally
from GSM8K, StrategyQA and QASC (`data/ir/`, `data/stage1_build/`, `data/react_sources/`). Those files are not in
git: public datasets are a shape reference here, not a shipped corpus. On a clean clone, 76 tests failed and 2
errored with `FileNotFoundError`, which reads as a broken repository rather than as missing optional data.

## Decision

- `mmc.core.local_data` defines `LocalDataMissing(FileNotFoundError)` and `require_local_file(path, how_to_build)`.
  The two file-backed loaders raise `LocalDataMissing`; tests that open those files directly call
  `require_local_file`.
- A `pytest_runtest_makereport` hook in `tests/conftest.py` reports a test that raises `LocalDataMissing` as
  skipped. The reason is the exception message: the missing path and the command that builds it.
- `test_no_unreachable_certification_levels` skips a stage whose generator raises `LocalDataMissing` instead of
  recording it as a failure.

Measured on 2026-11-30: without the data, the five affected files give 1,422 passed and 76 skipped; with it, 1,501
passed and none skipped.

## Alternatives considered

- **A `@pytest.mark.local_data` marker on each test.** Rejected: parametrized sweeps over every generator would need
  per-parameter marks, and a new file-backed generator would fail until someone added marks. Keying on the
  exception covers every test that reaches the loader.
- **Ship the data.** Rejected by the 2026-08-21 ruling: public datasets are a reference, not a corpus.
- **`pytest.skip` inside the loaders.** Rejected: production code must not depend on pytest, and a training run
  must fail loudly when its data is missing.

## Consequences

- A training run without the data still fails, with the same message; only the test suite turns it into a skip.
- A plain `FileNotFoundError` elsewhere still fails its test.
