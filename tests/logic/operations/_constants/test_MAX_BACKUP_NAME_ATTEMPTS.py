from simplibs.file.logic.operations._constants import MAX_BACKUP_NAME_ATTEMPTS


def test_max_backup_name_attempts_value() -> None:
    assert MAX_BACKUP_NAME_ATTEMPTS == 100
