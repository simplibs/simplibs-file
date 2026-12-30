import importlib
import os
from pathlib import Path
from types import SimpleNamespace
import pytest
from simplibs.file.logic._commons import sync_file

MODULE = importlib.import_module("simplibs.file.logic._commons.sync_file")


def _refusing_os(name: str) -> SimpleNamespace:
    def refuse(path, flags):
        raise PermissionError("read-only")

    return SimpleNamespace(name=name, O_RDONLY=0, O_RDWR=2, open=refuse)


def test_sync_file_flushes_a_real_file(tmp_path: Path) -> None:
    file = tmp_path / "a.bin"
    file.write_bytes(b"x")

    assert sync_file(file) is None


def test_sync_file_skips_a_read_only_file_on_windows(tmp_path: Path, monkeypatch) -> None:
    monkeypatch.setattr(MODULE, "os", _refusing_os("nt"))

    assert sync_file(tmp_path / "a.bin") is None


def test_sync_file_reports_a_refusal_elsewhere(tmp_path: Path, monkeypatch) -> None:
    monkeypatch.setattr(MODULE, "os", _refusing_os("posix"))

    with pytest.raises(PermissionError):
        sync_file(tmp_path / "a.bin")
