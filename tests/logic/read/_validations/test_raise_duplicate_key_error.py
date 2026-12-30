from pathlib import Path

from simplibs.exception import ConversionError
from simplibs.exception.testing import assert_exception_function

from simplibs.file import SimplibsFileError
from simplibs.file.logic.read._validations import raise_duplicate_key_error


def test_raise_duplicate_key_error_contract(subtests) -> None:
    path = Path("config.json")

    assert_exception_function(
        subtests,
        raise_duplicate_key_error,
        invalid_params=(path, "port"),
        exception_type=ConversionError,
        error_name="FILE_JSON_DUPLICATE_KEY",
        label=f"file '{path}'",
        value=str(path),
        problem=(
            f"File '{path}' contains a JSON object with a repeated key.",
            "Repeated key: 'port'.",
        ),
        expected="Every key of one JSON object written only once.",
        how_to_fix=(
            "Remove or rename the repeated key in the file.",
            "Pass reject_duplicate_keys=False to let the last value win.",
        ),
        exception=(SimplibsFileError, ValueError),
        verbose=False,
    )
