from simplibs.file.logic._commons._constants import MAX_NAME_BYTES


def test_max_name_bytes_value() -> None:
    assert MAX_NAME_BYTES == 255
