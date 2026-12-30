import os
import time
from pathlib import Path
# Inners
from .delete_draft import delete_draft
from .replace_with_retry import replace_with_retry


def publish_exclusively(
    draft_path: Path,
    target_path: Path,
    *,
    attempts: int = 5,
    delay: float = 0.05,
) -> None:
    """Give the draft its final name only if nothing holds that name.

    Args:
        draft_path: The completed, closed draft file.
        target_path: The name the draft becomes.
        attempts: How many times to try on Windows when a file is momentarily locked.
        delay: Base pause in seconds between attempts; grows with every attempt.
    """

    # 1. Windows — a rename never replaces an existing file there
    if os.name == "nt":
        for attempt in range(1, attempts):
            try:
                os.rename(draft_path, target_path)
                return
            except PermissionError:
                time.sleep(delay * attempt)
        os.rename(draft_path, target_path)
        return

    # 2. POSIX — a hard link is created only if the name is free
    try:
        os.link(draft_path, target_path)
    except FileExistsError:
        raise
    except OSError:

        # 3. No hard links on this filesystem — check, then swap (a small window remains)
        if os.path.lexists(target_path):
            raise FileExistsError(f"'{target_path}' already exists.") from None
        replace_with_retry(draft_path, target_path, attempts=attempts, delay=delay)
        return

    # 4. The target is in place; drop the draft's own name
    delete_draft(draft_path)


_DESIGN_NOTES = """
# publish_exclusively — "Create, Never Replace"

## Purpose
`os.replace` overwrites silently, so a check made before it cannot guarantee
`overwrite=False`. This step closes that window.

## How
* **Windows:** `os.rename` refuses an existing destination.
* **POSIX:** `os.link` refuses an existing name; the draft name is removed after.
* **No hard links** (some network and FAT filesystems): the existence is checked
  again right before `os.replace`. Only there is the guarantee not complete.
"""
