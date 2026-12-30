import pytest
from simplibs.exception import NotFoundError
from simplibs.file import SimplibsFileError, read_text


def test_the_mark_is_a_plain_exception() -> None:
    assert SimplibsFileError.__bases__ == (Exception,)


def test_a_card_is_caught_by_the_mark_and_by_its_own_types(tmp_path) -> None:
    with pytest.raises(SimplibsFileError) as info:
        read_text(tmp_path / "missing.txt")
    assert isinstance(info.value, NotFoundError)
    assert isinstance(info.value, FileNotFoundError)


def test_a_refused_argument_carries_the_mark() -> None:
    with pytest.raises(SimplibsFileError):
        read_text(42)


def test_a_wrapped_os_error_is_the_cause(tmp_path) -> None:
    target = tmp_path / "bad.txt"
    target.write_bytes(b"\xff")
    with pytest.raises(SimplibsFileError) as info:
        read_text(target)
    assert isinstance(info.value, UnicodeDecodeError)
    assert isinstance(info.value.__cause__, UnicodeDecodeError)
