import importlib
import os
from pathlib import Path
from types import SimpleNamespace
from simplibs.file.logic._commons import sync_folder

MODULE = importlib.import_module("simplibs.file.logic._commons.sync_folder")


def _fake_os(name: str, events: list, *, fail: bool = False) -> SimpleNamespace:
    def fsync(descriptor):
        events.append("fsync")
        if fail:
            raise OSError("not supported")

    return SimpleNamespace(
        name=name, O_RDONLY=0, fsync=fsync,
        open=lambda path, flags: events.append("open") or 7,
        close=lambda descriptor: events.append("close"),
    )


def test_sync_folder_does_nothing_on_windows(tmp_path: Path, monkeypatch) -> None:
    events: list = []
    monkeypatch.setattr(MODULE, "os", _fake_os("nt", events))

    sync_folder(tmp_path)

    assert events == []


def test_sync_folder_ignores_a_refusal_and_closes(tmp_path: Path, monkeypatch) -> None:
    events: list = []
    monkeypatch.setattr(MODULE, "os", _fake_os("posix", events, fail=True))

    sync_folder(tmp_path)

    assert events == ["open", "fsync", "close"]


def test_sync_folder_accepts_a_real_folder(tmp_path: Path) -> None:
    assert sync_folder(tmp_path) is None
