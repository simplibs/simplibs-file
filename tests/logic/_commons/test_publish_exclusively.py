import importlib
import os
from pathlib import Path
from types import SimpleNamespace
import pytest
from simplibs.file.logic._commons import publish_exclusively

MODULE = importlib.import_module("simplibs.file.logic._commons.publish_exclusively")


def _pair(folder: Path) -> tuple[Path, Path]:
    draft = folder / ".a.txt.abcd1234.draft"
    draft.write_bytes(b"new")
    return draft, folder / "a.txt"


def _refusing_link(source, destination):
    raise OSError("no hard links here")


def test_publish_exclusively_creates_the_target_and_drops_the_draft(tmp_path: Path) -> None:
    draft, target = _pair(tmp_path)

    publish_exclusively(draft, target)

    assert target.read_bytes() == b"new"
    assert not draft.exists()


def test_publish_exclusively_never_replaces(tmp_path: Path) -> None:
    draft, target = _pair(tmp_path)
    target.write_bytes(b"old")

    with pytest.raises(FileExistsError):
        publish_exclusively(draft, target)

    assert target.read_bytes() == b"old"


@pytest.mark.parametrize("exists", [False, True])
def test_publish_exclusively_without_hard_links(tmp_path: Path, monkeypatch, exists) -> None:
    draft, target = _pair(tmp_path)
    if exists:
        target.write_bytes(b"old")
    monkeypatch.setattr(MODULE, "os", SimpleNamespace(name="posix", link=_refusing_link, path=os.path))

    if exists:
        with pytest.raises(FileExistsError):
            publish_exclusively(draft, target)
        assert target.read_bytes() == b"old"
    else:
        publish_exclusively(draft, target)
        assert target.read_bytes() == b"new"


def test_publish_exclusively_on_windows_waits_out_a_short_lock(tmp_path: Path, monkeypatch) -> None:
    calls: list[int] = []

    def rename(source, destination):
        calls.append(1)
        if len(calls) == 1:
            raise PermissionError("locked")

    monkeypatch.setattr(MODULE, "os", SimpleNamespace(name="nt", rename=rename))

    publish_exclusively(*_pair(tmp_path), delay=0)

    assert len(calls) == 2


def test_publish_exclusively_on_windows_gives_up_after_the_last_attempt(tmp_path: Path, monkeypatch) -> None:
    def rename(source, destination):
        raise PermissionError("locked")

    monkeypatch.setattr(MODULE, "os", SimpleNamespace(name="nt", rename=rename))

    with pytest.raises(PermissionError):
        publish_exclusively(*_pair(tmp_path), attempts=2, delay=0)


def test_publish_exclusively_on_windows_makes_one_try_when_attempts_is_one(tmp_path: Path, monkeypatch) -> None:
    calls: list[int] = []
    monkeypatch.setattr(MODULE, "os", SimpleNamespace(name="nt", rename=lambda a, b: calls.append(1)))

    publish_exclusively(*_pair(tmp_path), attempts=1)

    assert calls == [1]


def test_publish_exclusively_links_then_drops_the_draft_on_posix(tmp_path: Path, monkeypatch) -> None:
    """Platform faked, so it runs everywhere."""
    draft, target = _pair(tmp_path)
    link = lambda source, destination: destination.write_bytes(source.read_bytes())
    monkeypatch.setattr(MODULE, "os", SimpleNamespace(name="posix", link=link))

    publish_exclusively(draft, target)

    assert target.read_bytes() == b"new"
    assert not draft.exists()


def test_publish_exclusively_passes_on_a_taken_name_on_posix(tmp_path: Path, monkeypatch) -> None:
    """A taken name is not mistaken for a filesystem without hard links."""
    def link(source, destination):
        raise FileExistsError("taken")

    monkeypatch.setattr(MODULE, "os", SimpleNamespace(name="posix", link=link))

    with pytest.raises(FileExistsError, match="taken"):
        publish_exclusively(*_pair(tmp_path))
