import pytest
from simplibs.file.logic.safe_writer._methods import open_draft


@pytest.mark.parametrize(
    "mode, expected",
    [("w", b"new"), ("wb", b"new"), ("a", b"oldnew"), ("ab", b"oldnew")],
)
def test_open_draft_writes_in_the_requested_mode(tmp_path, mode, expected) -> None:
    draft = tmp_path / "draft"
    draft.write_bytes(b"old")
    with open_draft(draft, mode=mode, encoding="utf-8", errors="strict", newline="\n") as handle:
        handle.write(b"new" if "b" in mode else "new")
    assert draft.read_bytes() == expected
