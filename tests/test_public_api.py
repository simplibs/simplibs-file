import importlib
from pathlib import Path

import pytest

PACKAGE_NAME = "file"

package = importlib.import_module(f"simplibs.{PACKAGE_NAME}")

EXPECTED: set[str] = {
    # Functions, the writer and its constant
    "read_bytes",
    "read_text",
    "read_lines",
    "iter_lines",
    "read_json",
    "write_bytes",
    "append_bytes",
    "write_text",
    "append_text",
    "write_lines",
    "write_aggregated",
    "write_json",
    "copy_file",
    "move_file",
    "delete_file",
    "backup_file",
    "file_size",
    "file_hash",
    "is_text_file",
    "SafeFileWriter",
    "IGNORE_DRAFTS",
    # Annotations
    "ByteCount",
    "EncodingErrors",
    "EncodingName",
    "HashAlgorithm",
    "NewlineMode",
    "TextCollection",
    "WriterMode",
    # The marker of the library
    "SimplibsFileError",
}

# The sub-packages of the root: besides the public names the package shows only these.
SUBPACKAGES: set[str] = {"actions", "annotations", "exceptions", "logic", "rules"}

# Names that are checked to be of the right kind.
CALLABLES: tuple[str, ...] = (
    "read_bytes",
    "read_text",
    "read_lines",
    "iter_lines",
    "read_json",
    "write_bytes",
    "append_bytes",
    "write_text",
    "append_text",
    "write_lines",
    "write_aggregated",
    "write_json",
    "copy_file",
    "move_file",
    "delete_file",
    "backup_file",
    "file_size",
    "file_hash",
    "is_text_file",
)
CLASSES: tuple[str, ...] = ("SafeFileWriter", "SimplibsFileError")

# The sub-packages that have an `__all__` of their own.
DOMAINS: dict[str, set[str]] = {
    "actions": {
        "ReadBytes",
        "ReadText",
        "ReadLines",
        "ReadJson",
        "WriteBytes",
        "AppendBytes",
        "WriteText",
        "AppendText",
        "WriteLines",
        "WriteAggregated",
        "WriteJson",
        "WriteBytesTo",
        "AppendBytesTo",
        "WriteTextTo",
        "AppendTextTo",
        "WriteLinesTo",
        "WriteAggregatedTo",
        "WriteJsonTo",
        "CopyFile",
        "CopyFileFrom",
        "MoveFile",
        "DeleteFile",
        "BackupFile",
        "FileSize",
        "FileHash",
    },
    "rules": {
        "ContentIs",
        "IsTextFile",
        "SizeIs",
    },
}

# The names of the root that are the very objects of a sub-package.
ORIGINS: dict[str, str] = {
    "ByteCount": "annotations",
    "EncodingErrors": "annotations",
    "EncodingName": "annotations",
    "HashAlgorithm": "annotations",
    "NewlineMode": "annotations",
    "TextCollection": "annotations",
    "WriterMode": "annotations",
    "SimplibsFileError": "exceptions",
    "read_bytes": "logic.read",
    "read_text": "logic.read",
    "read_lines": "logic.read",
    "iter_lines": "logic.read",
    "read_json": "logic.read",
    "write_bytes": "logic.write",
    "append_bytes": "logic.write",
    "write_text": "logic.write",
    "append_text": "logic.write",
    "write_lines": "logic.write",
    "write_aggregated": "logic.write",
    "write_json": "logic.write",
    "copy_file": "logic.operations",
    "move_file": "logic.operations",
    "delete_file": "logic.operations",
    "backup_file": "logic.operations",
    "file_size": "logic.inspection",
    "file_hash": "logic.inspection",
    "is_text_file": "logic.inspection",
    "SafeFileWriter": "logic.safe_writer",
    "IGNORE_DRAFTS": "logic.safe_writer",
}


def test_the_public_names_are_exactly_the_agreed_ones() -> None:
    assert set(package.__all__) == EXPECTED


def test_no_name_is_listed_twice() -> None:
    assert len(package.__all__) == len(set(package.__all__))


@pytest.mark.parametrize("name", sorted(EXPECTED))
def test_every_public_name_exists(name: str) -> None:
    assert hasattr(package, name)


def test_a_star_import_brings_exactly_the_public_names() -> None:
    namespace: dict = {}
    exec(f"from simplibs.{PACKAGE_NAME} import *", namespace)
    namespace.pop("__builtins__")
    assert set(namespace) == EXPECTED


def test_nothing_else_is_public() -> None:
    # Besides the public names, the package shows only its own sub-packages.
    public = {name for name in dir(package) if not name.startswith("_")}
    assert public - set(package.__all__) <= SUBPACKAGES


@pytest.mark.parametrize("name", CALLABLES)
def test_the_functions_are_callable(name: str) -> None:
    assert callable(getattr(package, name))


@pytest.mark.parametrize("name", CLASSES)
def test_the_classes_are_classes(name: str) -> None:
    assert isinstance(getattr(package, name), type)


@pytest.mark.parametrize("domain", sorted(DOMAINS))
def test_a_sub_package_lists_exactly_its_agreed_names(domain: str) -> None:
    module = importlib.import_module(f"simplibs.{PACKAGE_NAME}.{domain}")
    assert set(module.__all__) == DOMAINS[domain]
    assert len(module.__all__) == len(set(module.__all__))
    assert all(hasattr(module, name) for name in module.__all__)


@pytest.mark.parametrize(("name", "origin"), sorted(ORIGINS.items()))
def test_a_root_name_is_the_very_object_of_its_sub_package(name: str, origin: str) -> None:
    module = importlib.import_module(f"simplibs.{PACKAGE_NAME}.{origin}")
    assert getattr(package, name) is getattr(module, name), name


def test_the_package_is_marked_as_typed() -> None:
    assert (Path(package.__file__).parent / "py.typed").is_file()


# Add here, only where the library has them:
#   - the documented values of the root's constants
#   - names that must NOT be in the root (kept in a sub-package), asserted absent
#   - `__main__.py` exists, if the package can be run as a module
