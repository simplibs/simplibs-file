from pathlib import Path
from types import TracebackType
from typing import IO, Any
from simplibs.path import PathLike, normalize_path
from simplibs.validate import validate_call
# Outers
from ...annotations import EncodingErrors, EncodingName, NewlineMode, WriterMode
from ...exceptions import SimplibsFileError
# Inners
from ._methods import enter_writer, exit_writer, open_draft
from ._validations import raise_safe_writer_already_active_error


class SafeFileWriter:
    """Context manager for crash-safe file writing via a draft-and-swap strategy.

    Writes go into a private draft next to the target; the draft replaces the
    target in one atomic step, only when the `with` block ends without an
    exception. Any exception inside the block — or a failure of the swap itself —
    leaves the original file exactly as it was and removes the draft.

    Supports overwrite (`"w"`/`"wb"`) and append (`"a"`/`"ab"`). Append copies
    the existing content into the draft first, so its cost grows with the file.

    Example:
        with SafeFileWriter(path, mode="w") as handle:
            handle.write(content)
    """

    __slots__ = (
        "_target_path",
        "_mode",
        "_encoding",
        "_errors",
        "_newline",
        "_overwrite",
        "_sync",
        "_draft_path",
        "_handle",
    )

    # ----------------------------------------------------------------------
    # Constructor initialization
    # ----------------------------------------------------------------------
    @validate_call(exception=SimplibsFileError)
    def __init__(
        self,
        target_path: PathLike,
        *,
        mode: WriterMode = "w",
        encoding: EncodingName = "utf-8",
        errors: EncodingErrors = "strict",
        newline: NewlineMode = "\n",
        overwrite: bool = True,
        sync: bool = False,
        _validate_call: bool = True,
    ) -> None:
        """Prepare a writer for a target path and mode. Nothing touches the disk yet.

        Args:
            target_path: The file this writer will ultimately produce.
            mode: `"w"`/`"wb"` to overwrite, `"a"`/`"ab"` to append.
            encoding: Text encoding of the handle. Ignored in binary modes.
            errors: Handling of unencodable characters. Ignored in binary modes.
            newline: Line ending written for every `"\\n"` (`None` for the
                platform's own). Ignored in binary modes.
            overwrite: If False, an existing target is never replaced: entering
                raises, and so does the commit if the file appeared meanwhile.
                Ignored in append modes.
            sync: If True, force the finished file to stable storage before
                the swap completes (slower, survives a power loss).
            _validate_call: Reserved switch of `@validate_call`. False skips the
                validation of the arguments; trusted internal callers pass it.
        """

        # 1. Store the settings; the path is normalized once, here
        self._target_path = normalize_path(target_path)
        self._mode = mode
        self._encoding = encoding
        self._errors = errors
        self._newline = newline
        self._overwrite = overwrite
        self._sync = sync

        # 2. No draft and no handle yet
        self._draft_path: Path | None = None
        self._handle: IO[Any] | None = None

    # ----------------------------------------------------------------------
    # Context manager definition
    # ----------------------------------------------------------------------
    def __enter__(self) -> IO[Any]:
        """Create the draft and open it for writing."""

        # 1. A second entry would orphan the first draft
        if self._handle is not None:
            raise_safe_writer_already_active_error(self._target_path)

        # 2. Create and open the draft
        self._draft_path, self._handle = enter_writer(
            self._target_path,
            append=self._is_append,
            exclusive=self._is_exclusive,
            operation=self._operation,
            open_handle=self._open_draft,
        )

        # 3. Hand the open handle to the caller
        return self._handle

    def __exit__(
        self,
        exc_type: type[BaseException] | None,
        exc_value: BaseException | None,
        traceback: TracebackType | None,
    ) -> bool:
        """Commit the draft on success, discard it on any failure."""

        # 1. Take the state and reset it, so the instance can be entered again
        handle, draft_path = self._handle, self._draft_path
        self._handle, self._draft_path = None, None

        # 2. Commit or discard; nothing to do without a matching `__enter__`
        if handle is not None and draft_path is not None:
            exit_writer(
                handle,
                draft_path,
                self._target_path,
                failed=exc_type is not None,
                exclusive=self._is_exclusive,
                sync=self._sync,
                operation=self._operation,
            )

        # 3. Never suppress an exception
        return False

    # ----------------------------------------------------------------------
    # Internals
    # ----------------------------------------------------------------------
    @property
    def _is_append(self) -> bool:

        # 1. "a" or "ab"
        return "a" in self._mode

    @property
    def _is_exclusive(self) -> bool:

        # 1. Appending never counts as replacing
        return not self._overwrite and not self._is_append

    @property
    def _operation(self) -> str:

        # 1. The word used by the failure cards
        return "append" if self._is_append else "write"

    def _open_draft(self, draft_path: Path) -> IO[Any]:
        """Open the draft with the settings of this writer."""

        # 1. The settings are the state; the work is in `open_draft`
        return open_draft(
            draft_path,
            mode=self._mode,
            encoding=self._encoding,
            errors=self._errors,
            newline=self._newline,
        )


_DESIGN_NOTES = """
# SafeFileWriter — Draft-and-Swap Writing

## Purpose
The one place in the library that knows how to replace a file safely. Every
writer (`write_bytes`, `append_bytes`, and through them all the text and JSON
writers) goes through it unless the caller opts out with `use_draft=False`.

## State

| Attribute      | Role                                        |
| :------------- | :------------------------------------------ |
| `_target_path` | The normalized file to produce.             |
| `_mode` ...    | The settings given to the constructor.      |
| `_draft_path`  | The draft of the active `with`, else `None`. |
| `_handle`      | Its open handle, else `None`.               |

## Behaviour Lives in Plain Functions
`enter_writer`, `exit_writer` and `open_draft` in `_methods/` get the state as
arguments; the class only holds it.

## What It Guarantees
* The target is replaced in one `os.replace` — a reader sees the old file or
  the new one, never half of each.
* An exception inside the `with` block, a failed close and a failed swap all
  leave the original untouched and remove the draft.
* The draft has a unique name, so two writers never interleave and a crash
  leftover is never reused.
* Safe against a crashing PROCESS. Against a power loss only with `sync=True`
  (see `commit_draft`).
* The permissions of a replaced file are kept (`commit_draft`).

## One `with` at a Time
`__exit__` resets the state, so a finished instance can be entered again.
Entering an ACTIVE instance raises `StateError` — a second draft would orphan
the first. An `__exit__` with nothing to finish does nothing and suppresses
nothing.

## Symlinks
The path is normalized (symlinks resolved), so writing through a link replaces
the file the link points to and leaves the link in place.
"""
