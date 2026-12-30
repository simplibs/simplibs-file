from pathlib import Path

from simplibs.exception import StateError
from simplibs.exception.testing import assert_exception_function

from simplibs.file import SimplibsFileError
from simplibs.file.logic.safe_writer._validations import raise_safe_writer_already_active_error


def test_raise_safe_writer_already_active_error_contract(subtests) -> None:
    path = Path("notes.txt")

    assert_exception_function(
        subtests,
        raise_safe_writer_already_active_error,
        invalid_params=(path,),
        exception_type=StateError,
        error_name="SAFE_WRITER_ALREADY_ACTIVE",
        label=f"writer for '{path}'",
        value=str(path),
        problem=f"This writer for '{path}' is already inside a `with` block.",
        expected="A writer instance that is not currently in use.",
        how_to_fix="Use the handle of the outer block, or create a second SafeFileWriter.",
        exception=(SimplibsFileError, RuntimeError),
        verbose=False,
    )
