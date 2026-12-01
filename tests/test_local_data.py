"""mmc.core.local_data: a missing locally built file raises LocalDataMissing (conftest turns it into a skip)."""
import pytest

from mmc.core.local_data import LocalDataMissing, require_local_file


def test_a_missing_file_raises_local_data_missing_with_the_build_hint(tmp_path):
    with pytest.raises(LocalDataMissing, match="run the builder"):
        require_local_file(tmp_path / "absent.jsonl", "run the builder")


def test_local_data_missing_is_still_a_file_not_found_error():
    assert issubclass(LocalDataMissing, FileNotFoundError)


def test_a_present_file_is_returned(tmp_path):
    path = tmp_path / "present.jsonl"
    path.write_text("{}\n")
    assert require_local_file(path, "unused") == path
