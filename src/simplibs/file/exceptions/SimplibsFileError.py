class SimplibsFileError(Exception):
    """Marks every exception raised by simplibs-file.

    It is mixed into each error card the library raises and into the refusals
    of its validated functions and actions, so a caller can catch everything
    that came from this library with one `except SimplibsFileError`.
    """


_DESIGN_NOTES = """
# SimplibsFileError — Origin Marker of simplibs-file

## Purpose
A tag that says "this exception came from simplibs-file". It inherits only from
`Exception` and has no body: each card composes it with its own class
(`ConversionError`, `AccessError`, ...) and with a builtin or the caught error.

## What It Does Not Cover
A plain `TypeError` of Python for a missing or extra argument, an error raised
by `simplibs-path` while it works for this library (it carries its own mark),
and the card of the rule wrapped into `SizeIs` or `ContentIs`, which belongs to
the library of that rule.
"""
