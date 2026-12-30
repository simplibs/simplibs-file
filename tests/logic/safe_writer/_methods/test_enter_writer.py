import pytest
from simplibs.file import SimplibsFileError
from simplibs.file.logic.safe_writer._methods import enter_writer


def _open(draft_path):
    return draft_path.open("w", encoding="utf-8")


def test_enter_writer_returns_an_open_draft_next_to_the_target(tmp_path) -> None:
    target = tmp_path / "sub" / "file.txt"
    draft, handle = enter_writer(target, append=False, exclusive=False, operation="write", open_handle=_open)
    handle.close()
    assert draft.parent == target.parent
    assert draft.exists() and not target.exists()


def test_enter_writer_removes_the_draft_that_cannot_be_opened(tmp_path) -> None:
    def refusing(draft_path):
        raise PermissionError("denied")

    with pytest.raises(SimplibsFileError):
        enter_writer(tmp_path / "file.txt", append=False, exclusive=False, operation="write", open_handle=refusing)
    assert list(tmp_path.iterdir()) == []
