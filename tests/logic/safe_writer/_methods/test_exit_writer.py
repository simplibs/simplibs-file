import pytest
from simplibs.file.logic.safe_writer._methods import exit_writer


@pytest.mark.parametrize("failed, expected", [(False, "new"), (True, "old")])
def test_exit_writer_commits_or_discards(tmp_path, failed, expected) -> None:
    target, draft = tmp_path / "file.txt", tmp_path / "draft"
    target.write_text("old")
    handle = draft.open("w")
    handle.write("new")
    exit_writer(handle, draft, target, failed=failed, exclusive=False, sync=False, operation="write")
    assert handle.closed
    assert target.read_text() == expected
    assert not draft.exists()
