import os
import shutil
from pathlib import Path
# Inners
from .publish_exclusively import publish_exclusively
from .replace_with_retry import replace_with_retry
from .sync_folder import sync_folder


def commit_draft(
    draft_path: Path,
    target_path: Path,
    *,
    keep_mode: bool = True,
    stat_from: Path | None = None,
    exclusive: bool = False,
    sync: bool = False,
    attempts: int = 5,
    delay: float = 0.05,
) -> None:
    """Atomically replace `target_path` with the finished draft.

    Args:
        draft_path: The completed, closed draft file.
        target_path: The final destination the draft becomes.
        keep_mode: If True (default), the permissions of the file being replaced
            are copied onto the draft. A copy sets this to False, because it
            carries the permissions of its SOURCE.
        stat_from: A file whose permissions and times are copied onto the draft
            (the source of a copy).
        exclusive: If True, the draft is published only if nothing exists at
            `target_path`; an existing entry is never replaced.
        sync: If True, force the draft (and, where the OS allows, the folder)
            to stable storage — durable even across a power loss.
        attempts: How many times to try the swap on Windows when the target
            is momentarily locked (antivirus, indexer).
        delay: Base pause in seconds between attempts; grows with every attempt.
    """

    # 1. Durability — flush the data while the draft is still writable (the permissions
    #    applied below may make it read-only)
    if sync:
        with draft_path.open("r+b") as handle:
            os.fsync(handle.fileno())

    # 2. A copy takes the permissions and times of its source
    if stat_from is not None:
        shutil.copystat(stat_from, draft_path)

    # 3. A replacement keeps the permissions of the file being replaced (a new inode would otherwise reset them)
    elif keep_mode and target_path.is_file():
        try:
            shutil.copymode(target_path, draft_path)
        except OSError:
            pass

    # 4. Publish: exclusively, or by swapping; short Windows locks are retried inside
    if exclusive:
        publish_exclusively(draft_path, target_path, attempts=attempts, delay=delay)
    else:
        replace_with_retry(draft_path, target_path, attempts=attempts, delay=delay)

    # 5. Durability — persist the rename itself (not possible on Windows; best effort elsewhere)
    if sync:
        sync_folder(target_path.parent)


_DESIGN_NOTES = """
# commit_draft — the Atomic Swap

## Purpose
The last step of a draft write: the draft becomes the target.
One `os.replace`: readers see either the complete old file or the complete
new one, never a mixture.

---

## 1. Permissions Survive
`os.replace` puts a NEW inode in place, so the target would get the mode of the
draft instead of its own. A `0o600` secrets file would silently become
`0o644` (or the other way round). `shutil.copymode` copies the mode of the old
file onto the draft first. On Windows `copymode` only carries the read-only flag.

## 2. Windows Lock Retry
Delegated to `replace_with_retry`, which `move_file` shares.

## 2b. `keep_mode=False`
A COPY must end up with the permissions of its source (`copy2` semantics),
not with those of the file it replaces; `copy_atomically` passes `False`.

## 3. `sync` — Honest Durability
Atomic means "safe against a crashing PROCESS". Against a power loss the data
must also be flushed: `fsync` the draft before the swap, and on POSIX the
folder after it (`sync_folder`). Windows cannot fsync a folder.

The `fsync` comes BEFORE the permissions are applied. Flushing needs a writable
handle (on Windows), and the permissions of a read-only target or source would
refuse to give one.

## 4. `exclusive` — Never Replace
Used for `overwrite=False` and for backups; see `publish_exclusively`.

## Raises, Does Not Wrap
The caller (`SafeFileWriter`, `copy_atomically`) knows the context and builds
the failure card; this helper stays a thin OS step.
"""
