from simplibs.file.logic._commons._constants import MAX_DRAFT_ATTEMPTS


def test_max_draft_attempts_value() -> None:
    assert MAX_DRAFT_ATTEMPTS == 100
