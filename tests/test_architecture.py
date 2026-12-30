import ast
import fnmatch
import importlib
import re
from pathlib import Path

import pytest

PACKAGE_NAME = "file"  # the part after `simplibs.`, filled in by the generator

package = importlib.import_module(f"simplibs.{PACKAGE_NAME}")

PACKAGE = Path(package.__file__).parent
TESTS = Path(__file__).parent

# Every layer looks only at the layers before it (to the left).
LAYERS: list[str] = ["exceptions", "_commons", "annotations", "logic", "rules", "actions"]

# A circle that cannot be cut (code guide 4.5) lets one file import from a higher layer. Each exception names the file, the
# layer it imports from and the reason (the same as in the comment of the local import and in its notes). An exception that
# no import uses any more fails the test, so that it does not outlive the code.
ALLOWED_UPWARD_IMPORTS: dict[tuple[str, str], str] = {}  # e.g. {("core/raise_x.py", "modes"): "a local import breaks the circle core <-> modes"}

ROOT_FILES = {"__init__.py", "__main__.py"}

# A settings module, where the user overrides a hook as an attribute of the module, defines several names on purpose (code guide 3.1).
SETTINGS_MODULES: set[str] = set()  # e.g. {"settings/logging.py"}

# Test files that have no source file, by design, and folders whose tests are not mirrored one to one.
EXTRA_TEST_FILES = {"test_public_api.py", "test_architecture.py"}
UNMIRRORED_FOLDERS = {"integration"}

# Files that only define a value or compose one from ready logic (code guide 3.4) may have no `_DESIGN_NOTES`: paths relative to
# the package, as globs (`*` may also stand for more than one folder). A file listed here that has the notes still keeps them last.
DEFINITION_FILES: list[str] = []  # e.g. ["collections/*/direct/*.py", "collections/*/parametrized/*.py"]


def _sources() -> list[Path]:
    return sorted(path for path in PACKAGE.rglob("*.py") if "__pycache__" not in path.parts and "_old" not in path.relative_to(PACKAGE).parts)


def _relative(path: Path) -> str:
    return path.relative_to(PACKAGE).as_posix()


def _parse(path: Path) -> ast.Module:
    return ast.parse(path.read_text(encoding="utf-8"), filename=str(path))


def _top_level_names(tree: ast.Module) -> set[str]:
    names: set[str] = set()
    for node in tree.body:
        if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)):
            names.add(node.name)
        elif isinstance(node, ast.Assign):
            names.update(target.id for target in node.targets if isinstance(target, ast.Name))
        elif isinstance(node, ast.AnnAssign) and isinstance(node.target, ast.Name):
            names.add(node.target.id)
    return names


def _imported_modules(path: Path, tree: ast.Module) -> list[list[str]]:
    # Every module this file imports from the package, as dotted parts such as ['simplibs', NAME, 'registry', ...].
    parts = ["simplibs", PACKAGE_NAME, *path.relative_to(PACKAGE).with_suffix("").parts]
    package_parts = parts[:-1]  # the folder of a module, and the folder of an __init__ alike
    found: list[list[str]] = []
    for node in ast.walk(tree):
        if isinstance(node, ast.ImportFrom):
            if node.level:
                base = package_parts[: len(package_parts) - (node.level - 1)]
                if node.module:
                    found.append(base + node.module.split("."))
                else:
                    found.extend(base + [alias.name] for alias in node.names)
            elif node.module and node.module.split(".")[:2] == ["simplibs", PACKAGE_NAME]:
                found.append(node.module.split("."))
        elif isinstance(node, ast.Import):
            found.extend(
                alias.name.split(".") for alias in node.names if alias.name.split(".")[:2] == ["simplibs", PACKAGE_NAME]
            )
    return found


def test_the_package_was_found() -> None:
    assert len(_sources()) > 1


@pytest.mark.skipif(not LAYERS, reason="This library's folders are not layers (LAYERS is empty).")
def test_every_layer_looks_only_at_the_layers_to_its_left() -> None:
    problems: list[str] = []
    used: set[tuple[str, str]] = set()
    for path in _sources():
        relative = _relative(path)
        if relative in ROOT_FILES:
            continue
        own = relative.split("/")[0]
        assert own in LAYERS, f"{relative}: its folder is not a known layer"
        for target in _imported_modules(path, _parse(path)):
            if len(target) < 3:
                problems.append(f"{relative}: imports the package root ({'.'.join(target)})")
                continue
            layer = target[2]
            if layer not in LAYERS:
                problems.append(f"{relative}: imports {'.'.join(target)}, which is not a known layer")
            elif LAYERS.index(layer) > LAYERS.index(own):
                if (relative, layer) in ALLOWED_UPWARD_IMPORTS:
                    used.add((relative, layer))
                else:
                    problems.append(f"{relative}: layer '{own}' imports from the higher layer '{layer}' ({'.'.join(target)})")
    for key, reason in ALLOWED_UPWARD_IMPORTS.items():
        if not reason.strip():
            problems.append(f"{key[0]}: the allowed import of '{key[1]}' has no reason")
        if key not in used:
            problems.append(f"{key[0]}: the allowed import of '{key[1]}' is not used any more, remove it from ALLOWED_UPWARD_IMPORTS")
    assert problems == []


def test_every_file_is_named_after_the_thing_it_defines() -> None:
    # One file, one thing: `register_profile.py` defines `register_profile`.
    problems = [
        _relative(path)
        for path in _sources()
        if path.name not in ROOT_FILES and path.name != "__init__.py" and _relative(path) not in SETTINGS_MODULES and path.stem not in _top_level_names(_parse(path))
    ]
    assert problems == []


def _is_a_definition_file(path: Path) -> bool:
    return any(fnmatch.fnmatchcase(_relative(path), pattern) for pattern in DEFINITION_FILES)


def test_every_file_ends_with_its_design_notes() -> None:
    problems = []
    for path in _sources():
        tree = _parse(path)
        if "_DESIGN_NOTES" not in _top_level_names(tree):
            if not _is_a_definition_file(path):
                problems.append(_relative(path))
        elif path.name != "__main__.py" and not (
            isinstance(tree.body[-1], ast.Assign)
            and getattr(tree.body[-1].targets[0], "id", None) == "_DESIGN_NOTES"
        ):
            problems.append(f"{_relative(path)} (the notes are not the last statement)")
    assert problems == []


def test_every_source_file_has_its_test_file_in_the_mirrored_place() -> None:
    # tests/ mirrors src/: `a/b/name.py` is tested by `tests/a/b/test_name.py`.
    missing = []
    for path in _sources():
        if path.name == "__init__.py" or path.name in ROOT_FILES:
            continue
        expected = TESTS / path.relative_to(PACKAGE).parent / f"test_{path.stem}.py"
        if not expected.is_file():
            missing.append(expected.relative_to(TESTS).as_posix())
    assert missing == []


def test_every_test_file_belongs_to_a_source_file() -> None:
    # The other direction: no test file is left behind after its source was renamed or removed.
    known = {
        (TESTS / path.relative_to(PACKAGE).parent / f"test_{path.stem}.py").relative_to(TESTS).as_posix()
        for path in _sources()
    }
    leftovers = [
        path.relative_to(TESTS).as_posix()
        for path in sorted(TESTS.rglob("test_*.py"))
        if "_old" not in path.relative_to(TESTS).parts
        and path.relative_to(TESTS).as_posix() not in known
        and path.relative_to(TESTS).as_posix() not in EXTRA_TEST_FILES
        and path.relative_to(TESTS).parts[0] not in UNMIRRORED_FOLDERS
    ]
    assert leftovers == []


# -- Rules of the code guide that a script can measure (code guide 2.5, 4, 5, 7, 9) ----------------------------------------------


def test_every_folder_with_sources_has_an_init() -> None:
    folders = sorted({path.parent for path in _sources()})
    assert [_relative(folder) for folder in folders if not (folder / "__init__.py").is_file()] == []


def _registry_names(notes: str) -> set[str] | None:
    # The first column of the table under `## Internal Components Registry`; None where the notes have no such table.
    if "## Internal Components Registry" not in notes:
        return None
    table = notes.split("## Internal Components Registry", 1)[1].split("\n## ", 1)[0]
    return {line.split("|")[1].strip().strip("`") for line in table.splitlines() if line.startswith("| `")}


def test_the_registry_of_every_init_lists_everything_inside_the_folder() -> None:
    # What is exported through the folder may be listed too (names of classes, re-exports); what lies inside must not be left out.
    problems = []
    for path in _sources():
        if path.name != "__init__.py":
            continue
        notes = next(
            (node.value.value for node in _parse(path).body
             if isinstance(node, ast.Assign) and getattr(node.targets[0], "id", None) == "_DESIGN_NOTES" and isinstance(node.value, ast.Constant)),
            "",
        )
        listed = _registry_names(notes)
        if listed is None:
            continue
        listed = {name.removesuffix(".py") for name in listed}
        inside = {item.stem for item in path.parent.glob("*.py") if item.name != "__init__.py"}
        inside |= {item.name for item in path.parent.iterdir() if item.is_dir() and item.name != "__pycache__" and any(item.rglob("*.py"))}
        if inside - listed:
            problems.append(f"{_relative(path)}: not in the registry: {sorted(inside - listed)}")
    assert problems == []


def _is_no_return(annotation: ast.expr | None) -> bool:
    return (isinstance(annotation, ast.Name) and annotation.id == "NoReturn") or (isinstance(annotation, ast.Attribute) and annotation.attr == "NoReturn")


def test_every_raise_function_is_marked_no_return() -> None:
    problems = []
    for path in _sources():
        for node in _parse(path).body:
            if isinstance(node, ast.FunctionDef) and node.name.lstrip("_").startswith("raise_") and not _is_no_return(node.returns):
                problems.append(f"{_relative(path)}: {node.name} is not annotated `-> NoReturn`")
    assert problems == []


CARD_TEXT_FIELDS = {"problem", "context", "how_to_fix"}


def test_a_card_field_with_one_line_is_a_string_and_not_a_one_element_tuple() -> None:
    problems = []
    for path in _sources():
        for node in ast.walk(_parse(path)):
            if isinstance(node, ast.Call):
                for keyword in node.keywords:
                    if keyword.arg in CARD_TEXT_FIELDS and isinstance(keyword.value, (ast.Tuple, ast.List)) and len(keyword.value.elts) == 1:
                        problems.append(f"{_relative(path)}:{keyword.value.lineno}: `{keyword.arg}` is a one-element tuple")
    assert problems == []


STEP_COMMENT = re.compile(r"^\s*#\s(\d+(?:\.\d+)*)\.\s")


def test_step_numbers_in_comments_never_go_down_inside_a_function() -> None:
    problems = []
    for path in _sources():
        tree = _parse(path)
        lines = path.read_text(encoding="utf-8").splitlines()
        functions = [
            node for owner in [tree, *[n for n in tree.body if isinstance(n, ast.ClassDef)]] for node in owner.body
            if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef))
        ]
        for function in functions:
            nested = {
                line
                for inner in ast.walk(function)
                if inner is not function and isinstance(inner, (ast.FunctionDef, ast.AsyncFunctionDef))
                for line in range(inner.lineno, (inner.end_lineno or inner.lineno) + 1)
            }
            previous: tuple[int, ...] = ()
            for number in range(function.lineno, (function.end_lineno or function.lineno) + 1):
                match = STEP_COMMENT.match(lines[number - 1]) if number not in nested else None
                if match:
                    current = tuple(int(part) for part in match.group(1).split("."))
                    if current < previous:
                        problems.append(f"{_relative(path)}:{number}: step {match.group(1)} comes after a higher number")
                    previous = current
    assert problems == []


def _imported_paths(path: Path, node: ast.ImportFrom) -> list[tuple[Path, list[str]]]:
    # Where an import of this package leads: the folder it starts from and the names (folders and files) it goes through.
    own = f"simplibs.{PACKAGE_NAME}"
    if node.level:
        base = path.parent
        for _ in range(node.level - 1):
            base = base.parent
        parts = node.module.split(".") if node.module else []
    elif node.module and (node.module == own or node.module.startswith(f"{own}.")):
        base, parts = PACKAGE, node.module.split(".")[2:]
    else:
        return []
    if node.module is None:
        return [(base, [alias.name]) for alias in node.names]
    return [(base, parts)]


def test_an_underscore_name_is_reached_only_from_the_folder_that_holds_it_and_from_below() -> None:
    # Code guide 2.5: what has an underscore is for its folder and below. A `shared_api/` folder is the one place that may reach into it.
    problems = []
    for path in _sources():
        if "shared_api" in path.relative_to(PACKAGE).parts:
            continue
        for node in ast.walk(_parse(path)):
            if not isinstance(node, ast.ImportFrom):
                continue
            for base, parts in _imported_paths(path, node):
                current = base
                for part in parts:
                    if part.startswith("_") and not part.startswith("__") and not path.is_relative_to(current):
                        problems.append(f"{_relative(path)}:{node.lineno}: reaches into `{part}` of {_relative(current / 'x') if current != PACKAGE else '.'}")
                    current = current / part
    assert problems == []
