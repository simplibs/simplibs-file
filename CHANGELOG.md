# Changelog

All notable changes to this project will be documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/),
and this project adheres to [Semantic Versioning](https://semver.org/).

---

## [1.0.1] - 2026-12-31

### 🐛 Fixed

* On Python 3.13+, the card for a text the `idna` codec cannot encode now gives the codec's own
  reason instead of blaming a single character
* The tests of too deep JSON nesting no longer depend on the stack size of the machine, which
  made them fail on Python 3.14
* A test no longer takes `cp0000` for an unknown encoding: Python 3.14 on Windows knows it

---

## [1.0.0] - 2026-12-30

The first stable release: the public API is now covered by Semantic Versioning.

### ⚠️ Breaking

* `rename_file` and the `RenameFile` action are removed — use `move_file` / `MoveFile`
* `read_json` refuses `NaN`, `Infinity` and `-Infinity`; pass `allow_nan=True` to accept them
* The minimum versions of the simplibs dependencies are raised (`path` 1.0.0, `exception` 1.5.1,
  `rules` 1.2.0, `validate` 1.3.1, `actions` 1.2.0)

### ✨ Added

* `read_json` / `ReadJson` accept `reject_duplicate_keys=True`: a repeated key in a JSON object
  is refused (`FILE_JSON_DUPLICATE_KEY`) instead of the last value silently winning
* `SimplibsFileError` — every error card of the library and every refusal of its functions and
  actions can be caught by it
* A wrapped OS, decoding or JSON error is now the `__cause__` of the card
* `move_file(..., sync=False)`; a move to another device is now always flushed
* `write_json(..., errors="strict")`
* `SafeFileWriter(..., overwrite=True)`
* `read_json(..., allow_nan=False)`

### 🔒 Changed

* `overwrite=False` of the writers and `copy_file`, and the name taken by `backup_file`, can no
  longer be lost to a file created in the meantime
* A draft that replaces an existing file, or holds a copy, is readable by its owner only until committed

### 🐛 Fixed

* `delete_file(force=True)` no longer changes a file's mode outside Windows, and restores it on
  Windows when the deletion fails
* `sync=True` no longer fails for a read-only source or target (on POSIX)
* `read_json` reports too deep nesting and too long numbers as `ConversionError`
* UTF-16 text without a BOM no longer leaks a bare `UnicodeError`
* A text the `idna` codec cannot encode is a card too, not a bare `UnicodeError`
* Entering an active `SafeFileWriter` raises `StateError` instead of orphaning a draft
* `write_bytes` and `append_bytes` accept a non-contiguous `memoryview`

---

## [0.1.0] - 2026-10-17

### ✨ Added

#### Read — a file in, its content out

* `read_bytes(path)` — the raw content; the core every other reader is built on
* `read_text(path, *, encoding="utf-8-sig", errors="strict")` — the whole
  text, BOM-tolerant, line endings normalized to `"\n"`
* `read_lines(path, *, encoding, errors, keep_ends=False)` — a list of lines;
  only `\n`, `\r\n` and `\r` end a line, and with `keep_ends=True` every line
  keeps its original ending
* `iter_lines(...)` — the lazy counterpart of `read_lines`; the path is checked
  when called, the content while iterating
* `read_json(path, *, encoding, errors)` — reads and parses JSON; a syntax
  error is a card with the line and column
* Bytes are decoded in memory, so an undecodable file is a `ConversionError`
  card instead of a bare `UnicodeDecodeError`

#### Write — content in, a file out

* `write_bytes(path, data, *, overwrite=True, use_draft=True, sync=False)` —
  the first core writer; `data` may be `bytes`, `bytearray` or `memoryview`
* `append_bytes(path, data, *, use_draft=False, sync=False)` — the second core
  writer; creates the file when it is missing; `data` may be `bytes`, `bytearray` or `memoryview`
* `write_text`, `append_text` — encode in memory first, so an unencodable
  character fails before the disk is touched; deterministic defaults (`utf-8`
  without BOM, `"\n"` line endings); a BOM is never appended into the middle
  of a file
* `write_lines`, `write_aggregated`, `write_json` — one item per line, joined
  fragments with a separator, and a serialized JSON document; all build the
  text and hand it to `write_text`
* An empty collection gives an empty file in `write_lines` and `write_aggregated`, even with
  `trailing_newline=True`; a JSON value that cannot be serialized — including nesting deeper than
  the recursion limit — is a `ConversionError` card, never a bare `RecursionError`
* The target's folder is created when missing; a directory at the target is a
  `StateError`; `overwrite=False` raises `AlreadyExistsError`

#### Operations — work with the file itself

* `copy_file(source, destination, *, overwrite=False, sync=False)` — atomic
  copy keeping permissions and times; the destination is always a file path
* `move_file(source, destination, *, overwrite=False)` — moves or renames across
  folders **and devices**; a symlink is moved as a link; a case-only rename is
  allowed on Windows
* `rename_file` — the old name of `move_file` (the same function)
* `delete_file(path, *, missing_ok=False, force=False)` — deletes a file or a
  symlink, never the link's target; `force` clears the read-only flag
* `backup_file(path, *, suffix=".bak", timestamp=True, sync=False)` — an atomic
  backup next to the file that never overwrites an older one

#### Inspection — ask a file about itself

* `file_size(path)` — the size in bytes from one `stat`
* `file_hash(path, *, algorithm="sha256", chunk_size=1_048_576)` — the hex digest
  of the content, read in chunks; `md5` and `sha1` are declared non-security so
  they also work on FIPS-restricted systems
* `is_text_file(path, *, sample_size=8192, encoding="utf-8")` — a predicate that
  never raises for disk problems

#### Safe writing

* `SafeFileWriter` — a context manager for crash-safe writing by draft and swap:
  the target is replaced in one atomic step only when the block ends without an
  exception; a failed block, a failed close and a failed swap all leave the
  original untouched and remove the draft; permissions of the replaced file are
  kept; `sync=True` makes the result survive a power loss
* The draft name is shortened by characters and by bytes, so a very long or multi-byte file name
  never exceeds the 255-byte limit of Linux and macOS
* `IGNORE_DRAFTS` — a scanner `ignore_names` pattern for leftover drafts
  (opt-in: `DEFAULT_IGNORE_NAMES | IGNORE_DRAFTS`)

#### Rules — `simplibs.file.rules`

* `IsTextFile` — a readable file whose beginning looks like text
* `SizeIs(rule)` and `ContentIs(rule, *, encoding, max_bytes)` — lenses that point
  any numeric or string rule of `simplibs-rules` at a file's size or at the
  beginning of its text; the failure card is the wrapped rule's own, labelled
  `source.size` / `source.content`
* Every rule returns a strict `bool` without raising, describes itself
  (`describe()`), composes with `&`, `|` and `~`, and combines with the path
  rules of `simplibs-path`

#### Actions — `simplibs.file.actions`

* Read: `ReadBytes`, `ReadText`, `ReadLines`, `ReadJson`
* Write, the content flows: `WriteBytes`, `AppendBytes`, `WriteText`,
  `AppendText`, `WriteLines`, `WriteAggregated`, `WriteJson`
* Write, the path flows: `WriteBytesTo`, `AppendBytesTo`, `WriteTextTo`,
  `AppendTextTo`, `WriteLinesTo`, `WriteAggregatedTo`, `WriteJsonTo`
* Operations: `CopyFile`, `CopyFileFrom`, `MoveFile`, `RenameFile`, `DeleteFile`,
  `BackupFile`
* Inspection: `FileSize`, `FileHash`
* Chainable with `>>`, `&` and `|`, awaitable through `acall`, and usable directly
  behind a `Rule` (`IsTextFile() >> ReadText()`)

#### Annotations

* `EncodingName` — a text encoding Python can both encode and decode with
  (rejects `"rot13"`, `"base64"` and unknown names)
* `EncodingErrors` — the error handlers that work in both directions
* `NewlineMode` — `"\n"`, `"\r\n"`, `"\r"` or `None` for the platform's own
* `ByteCount` — a positive number of bytes (rejects zero, negatives and `bool`)
* `TextCollection` — a collection of texts for lines and fragments (rejects a bare
  string, a generator and non-text items)
* `HashAlgorithm` — the twelve fixed-length algorithms of `hashlib`
* `WriterMode` — the four open modes `SafeFileWriter` supports

#### Package Layout

* `simplibs.file` exports the functions, `SafeFileWriter`, `IGNORE_DRAFTS` and the
  seven annotations directly; `rules` and `actions` are domain packages with their
  own `__all__`
* `PathLike` is reused from `simplibs.path`

#### Documentation

* Main `README.md` with quick start, package structure and platform notes
* Detailed reference for each part: read, write, operations, inspection and
  safe writer under `docs/logic/`, plus rules, actions and annotations, each
  function and class documented with parameters, return values, raised errors,
  examples and the logic behind it

#### Quality Assurance

* Test suite mirroring the source layout, covering functions, rules, actions,
  helpers and error diagnostics
* Contract tests for every rule (`assert_rule_contract`) and action
  (`assert_action`)
* Platform-aware tests for symlinks and permissions, skipped where the platform
  or privileges do not allow them

#### Dependencies

* `simplibs-path` — the paths themselves; `PathLike`, normalization and the
  public `simplibs.path.tools` toolkit
* `simplibs-exception` — structured exceptions for every diagnostic
* `simplibs-validate` — `@validate_call` on every public function and the
  annotation types written as `typing.Annotated` with a predicate
* `simplibs-rules` — the `Rule` engine behind `simplibs.file.rules`
* `simplibs-actions` — the `Action` abstraction behind `simplibs.file.actions`

---

## Legend

* 🔄 **Changed** — modifications to existing functionality
* ✨ **Added** — new features and components
* 🐛 **Fixed** — bug fixes
* 📋 **Improved** — enhancements to existing features
* ⚠️ **Deprecated** — deprecated functionality (not used yet in this
  project)
* 🗑️ **Removed** — removed functionality (not used yet in this project)
